"""The video composition rig, piece by piece.

The composition of the final clip is deterministic offline code — these are
the regression guards for its stages, on synthetic arrays: the sprite
anchoring math, the alpha rules, the pan window over the margin canvas (the
splice invariance: margin width == pan travel means the first pan frame is
the zoom's last frame), the canvas-less filler, the freeze-and-speak, the
junction dissolve and the caption window. The full pipeline and the real
byte-match controls live in tests/integration/test_video_compose.py.
"""

import importlib.util
import sys
from pathlib import Path

import numpy as np
import pytest

from pipeline import settings

ROOT = settings.ROOT

spec = importlib.util.spec_from_file_location(
    "video_compose", ROOT / "scripts" / "video_compose.py"
)
vc = importlib.util.module_from_spec(spec)
sys.modules["video_compose"] = vc
spec.loader.exec_module(vc)

H, W = 480, 832
SPRITE_H = 280


def a_sprite(w=90, h=SPRITE_H, head_gap=5, opaque_col=10):
    """A synthetic RGBA sprite: transparent border, opaque from (head_gap,
    opaque_col), so sprite_stats reads exactly those."""
    a = np.zeros((h, w, 4), dtype=np.uint8)
    a[head_gap:, opaque_col:, :3] = 200
    a[head_gap:, opaque_col:, 3] = 255
    return a.astype(np.float32)


def test_a_script_sprites_anchor_on_their_own_left_edge_and_head_top():
    sprite = a_sprite(head_gap=5, opaque_col=10)
    top, left = vc.sprite_stats(sprite)
    assert (top, left) == (5, 10)
    # HEAD_Y is the frame row her hair top must sit on
    y_top = vc.HEAD_Y - top
    assert y_top == vc.HEAD_Y - 5


def test_prep_clips_invisible_alpha_against_lanczos_ringing(tmp_path):
    from PIL import Image

    im = np.zeros((20, 10, 4), dtype=np.uint8)
    im[..., :3] = 120
    im[..., 3] = 4          # below the clip: must come out exactly 0
    im[10, 5, 3] = 250      # one visible pixel
    im[10, 5, :3] = 9
    p = tmp_path / "s.png"
    Image.fromarray(im).save(p)

    out = vc.prep(p, (0, 0, 10, 20), 40)   # scale 20 -> 40 (width 10 -> 20)
    assert out.shape == (40, 20, 4)
    # LANCZOS smears, but every alpha below 8 is clipped to exactly zero
    assert out[..., 3][out[..., 3] < 8].sum() == 0
    assert out[20, 10, :3].max() > 0        # the visible pixel survives


def test_composite_blends_by_alpha_and_clips_at_the_frame_borders():
    base = np.full((H, W, 3), 10.0, dtype=np.float32)
    sprite = a_sprite(h=100, head_gap=0, opaque_col=0)
    sprite[..., 3] = 128.0                  # half alpha everywhere
    vc.composite(base, sprite, 0, head_y=0, H=H, W=W)
    # half-alpha region: 10*(1-a) + 200*a with a = 128/255
    a = 128.0 / 255.0
    assert abs(base[50, 50, 0] - (10 * (1 - a) + 200 * a)) < 1e-3
    # a sprite past the frame is a no-op, not a crash
    base2 = np.full((H, W, 3), 10.0, dtype=np.float32)
    vc.composite(base2, sprite, W + 500, head_y=0, H=H, W=W)
    assert (base2 == 10.0).all()
    # a sprite tall enough to pass the frame's bottom clips there, not OOB
    base3 = np.full((H, W, 3), 10.0, dtype=np.float32)
    tall = a_sprite(h=400, head_gap=0, opaque_col=0)
    vc.composite(base3, tall, 0, head_y=vc.HEAD_Y, H=H, W=W)
    assert base3[H - 1, 50, 0] > 100        # composited all the way down


def test_smoothstep_eases_the_pan():
    assert vc.smoothstep(-1) == 0.0
    assert vc.smoothstep(0) == 0.0
    assert vc.smoothstep(1) == 1.0
    assert vc.smoothstep(2) == 1.0
    assert vc.smoothstep(0.5) == 0.5


def test_pan_window_slides_over_the_canvas_and_lands_on_the_scene():
    """The pan grammar over a margin canvas: the strip fills the window's
    left at the start and is consumed by the end; with a canvas whose scene
    part is the frame itself, the landing window is exactly the frame."""
    frame = np.random.default_rng(7).uniform(0, 255, (H, W, 3)).astype(np.float32)
    canvas = np.zeros((512, vc.TRAVEL + W, 3), dtype=np.float32)
    canvas[:, :vc.TRAVEL] = 7.0             # a synthetic generated strip
    canvas[16:16 + H, vc.TRAVEL:] = frame   # scene pasted 1:1 (center rows)
    win_start = vc.pan_window(canvas, 0.0, vc.TRAVEL, H, W)
    win_end = vc.pan_window(canvas, 1.0, vc.TRAVEL, H, W)
    assert win_start.shape == (H, W, 3)
    # at the start the whole travel-wide strip shows on the left... (the
    # seam band ±14 px around the mask boundary is Gaussian-softened)
    assert (win_start[:, :vc.TRAVEL - 14] == 7.0).all()
    # ...and the scene begins right of it, shifted by the strip width
    assert (win_start[:, vc.TRAVEL + 14:] == frame[:, 14:W - vc.TRAVEL]).all()
    # at the end the strip is fully consumed: the window is the pure frame
    assert (win_end == frame).all()


def test_pan_window_center_crops_a_taller_canvas_and_softens_the_seam():
    canvas = np.random.default_rng(3).uniform(0, 255, (512, 1024, 3)).astype(np.float32)
    win = vc.pan_window(canvas, 0.5, 134, H, W)
    assert win.shape == (H, W, 3)
    # vertical center crop: rows 16..16+H of the canvas
    sx = round(134 - 110 * 0.5)
    raw = canvas[16:16 + H, sx:sx + W]
    # the mask boundary (seam = margin_w - sx) is Gaussian-softened ±14 px:
    # everywhere else the window is the raw slice
    seam = 134 - sx
    mask = np.ones(W, dtype=bool)
    mask[max(seam - 14, 0):min(seam + 14, W)] = False
    assert (win[:, mask] == raw[:, mask]).all()
    assert np.abs(win[:, ~mask] - raw[:, ~mask]).mean() > 0  # softened there


def test_filler_window_returns_a_full_frame_and_respects_the_travel():
    frame = np.random.default_rng(5).uniform(0, 255, (H, W, 3)).astype(np.float32)
    win0 = vc.filler_window(frame, 0.0, vc.TRAVEL, H, W)
    assert win0.shape == (H, W, 3)
    # at t=0 the window starts at x0=TRAVEL over [ext, frame]: the frame part
    # fills the window from x0+TRAVEL... but ext==TRAVEL wide means the frame
    # starts exactly at x0 -> the visible frame part equals frame[:, 0:]
    assert (win0 == frame).all()


def test_freeze_and_speak_holds_the_last_frame_for_the_voice():
    frames = np.random.default_rng(1).uniform(0, 255, (81, H, W, 3)).astype(np.float32)
    out = vc.freeze_and_speak(frames.copy())
    expected = 81 + max(0, vc.SWAP + vc.VOICE_HOLD_FRAMES + 4 - 81)
    assert out.shape[0] == expected
    assert (out[-1] == out[-2]).all()       # frozen
    assert (out[expected - 1] == out[80]).all()  # the held frame is the last pan frame


def test_the_junction_dissolve_bridges_only_the_splice_frames():
    """The director's junction treatment: frames ZOOM_END-1 .. +5 fade
    toward the zoom's last frame; nothing else moves."""
    out = np.random.default_rng(9).uniform(0, 255, (110, H, W, 3)).astype(np.float32)
    before = out.copy()
    vc.soften_junction(out)
    # the anchor frame itself is untouched (it IS the zoom's last frame)
    assert (out[vc.ZOOM_END - 1] == before[vc.ZOOM_END - 1]).all()
    # the approved weighting: six slots starting AT the anchor frame, each
    # blended by smoothstep((k+1)/6) — the first slot is a self-blend (the
    # anchor fades into itself) and the last has w == 1, so the visible
    # cross-fade lives on frames ZOOM_END..+4
    for k, f in enumerate(range(vc.ZOOM_END - 1, vc.ZOOM_END - 1 + vc.JUNCTION_DISSOLVE)):
        w = vc.smoothstep((k + 1) / vc.JUNCTION_DISSOLVE)
        expected = (before[vc.ZOOM_END - 1] * (1 - w) + before[f] * w).astype(np.float32)
        assert (out[f] == expected).all(), f"frame {f}: wrong dissolve weight"
    assert (out[:vc.ZOOM_END - 1] == before[:vc.ZOOM_END - 1]).all()
    assert (out[vc.ZOOM_END + 5:] == before[vc.ZOOM_END + 5:]).all()


def test_burn_caption_draws_only_from_the_swap_on(tmp_path):
    """The caption is synchronized to the Italian line: nothing before it."""
    from PIL import Image, ImageFont

    font = _a_font(tmp_path)
    frames = np.zeros((100, H, W, 3), dtype=np.float32) + 40.0
    out = frames.copy()
    vc.burn_caption(out, "Test caption", str(font), H, W)
    changed = (np.abs(out - frames).mean(axis=(1, 2, 3)) > 0)
    assert not changed[:vc.SWAP].any()      # silent before the line starts
    assert changed[vc.SWAP:].all()          # burned in from the swap on


def _a_font(tmp_path):
    """A real TTF whatever the machine has (macOS system font, or the
    Linux CI's DejaVu), so the text drawing tests run everywhere."""
    from PIL import ImageFont

    for candidate in [vc.CAPTION_FONT,
                      "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        try:
            return Path(ImageFont.truetype(candidate, 26).path)
        except OSError:
            continue
    pytest.skip("no truetype font on this machine")
