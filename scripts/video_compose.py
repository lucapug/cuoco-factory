"""Final composition for a record's clip: the pilot I2V clip (its zoom-out is
the approved first movement) with the digital pan over the outpainted margin
canvas + the nonna two-pose rig (enters pointing, swaps to arms-open when the
line starts) + the freeze-and-speak + the English caption burned in at the
bottom + the recipe-book title (Snell Roundhand + translation) + the voice
mux, delayed to the swap moment.

Control: with the 095 inputs and ``--pose2-height 280`` this reproduces the
director-approved ``final-095-v9.mp4`` BYTE-FOR-BYTE (verified 2026-12-24).
The production default is 290 (the bust rests on the bottom edge — the
director-approved fix, ``final-095-v17-bustofix.mp4``).

    uv run --with imageio --with imageio-ffmpeg --with numpy --with pillow \
        python scripts/video_compose.py \
        runs/video-pilot-095/095/media/pilot.mp4 out.mp4 \
        runs/outpaint-margin-095/media/margins 134 \
        --title "Lagane e ceci" --title-en "(Lagane with chickpeas)" \
        --caption "Wide as hunger, good as home!" \
        --voice runs/20261222T114930Z-batch/095/media/voice.wav \
        --pose2-height 280

Per record, from data/recipes_100.csv + the batch run: title (recipe name,
title case with lowercase "e"), title-en (planner translation), caption
(caption_en), voice (the accepted voice.wav), pilot (the accepted clip),
margins (the outpainted margin canvas PNGs for this record, 1024x512).

The composition is also a library: every stage is a function on plain
arrays (unit-tested in tests/unit/test_video_compose.py, end-to-end with
determinism and the real byte-match control in
tests/integration/test_video_compose.py). The default fonts are the macOS
system ones; ``--caption-font/--title-font/--sub-font`` exist so the same
composition can run (and be tested) where those fonts do not exist.

Toolchain rules (handoff § 23 dic): margin canvases are PNG, never mp4
(BGR/lossy round-trip); never re-grade colors from the imageio readback of
Job mp4s (color-matrix shifted) — the director's player is the judge; this
script's symmetric read->compose->write cycle preserves colors.
"""

import argparse
import subprocess
from pathlib import Path

import imageio.v3 as iio
import imageio_ffmpeg
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter

REPO = Path(__file__).resolve().parent.parent
SPRITES = REPO / "casting" / "sprites"

# the two poses are THE GRANDMOTHER (recipe-independent sprite assets in the
# repo, rebuilt by scripts/sprite_cutouts.py); the crop boxes are calibrated
# on those exact files — do not retune per recipe
POSE1 = (SPRITES / "pose1-clean2.png", (300, 60, 1165, 1254), 383)   # pointing
POSE2_BOX = (110, 78, 910, 748)                                     # arms-open
HEAD_Y, HOME2 = 190, 8

FPS = 16
ZOOM_END, PAN_END, TRAVEL = 32, 80, 110   # the digital pan on the pilot's own tail
IN_FROM, IN_TO, SWAP = 36, 64, 66
VOICE_HOLD_FRAMES = round(2.5 * FPS)      # freeze-and-speak after the swap
JUNCTION_DISSOLVE = 6                     # frames bridging zoom -> pan (director, 2026-12-24)

CAPTION_FONT = "/System/Library/Fonts/Helvetica.ttc"
TITLE_FONT = "/System/Library/Fonts/SnellRoundhand.ttc"
SUB_FONT = "/System/Library/Fonts/Supplemental/Georgia Italic.ttf"
CREAM, SHADOW = (244, 232, 205), (24, 16, 10)


def parse_args(argv=None):
    p = argparse.ArgumentParser(description=__doc__,
                                formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("pilot", help="the accepted I2V pilot clip for the record")
    p.add_argument("out", help="final mp4 (with audio)")
    p.add_argument("margins", nargs="?", default=None,
                   help="dir of outpainted margin-canvas f*.png (1024x512); "
                        "omitted = per-row transported scene band as filler")
    p.add_argument("margin_w", nargs="?", type=int, default=128,
                   help="strip width inside that canvas (px, default 128)")
    p.add_argument("--title", required=True, help="recipe title, title case")
    p.add_argument("--title-en", required=True, help="English translation in brackets")
    p.add_argument("--caption", required=True, help="English caption, burned in")
    p.add_argument("--voice", required=True, help="the accepted voice.wav")
    p.add_argument("--pose2-height", type=int, default=290,
                   help="arms-open sprite height in px (290 = production, "
                        "the bust rests on the bottom edge; 280 = the "
                        "final-095-v9.mp4 byte-match control)")
    p.add_argument("--caption-font", default=CAPTION_FONT)
    p.add_argument("--title-font", default=TITLE_FONT)
    p.add_argument("--sub-font", default=SUB_FONT)
    p.add_argument("--no-junction-dissolve", action="store_true",
                   help="skip the 6-frame dissolve bridging zoom and pan "
                        "(the approved junction treatment; off reproduces "
                        "the final-095-v9.mp4 historical control)")
    return p.parse_args(argv)


def sprite_stats(arr):
    """(top row, left column) of the sprite's opaque content."""
    rows = np.where(arr[..., 3] > 40)[0]
    top = int(rows[0])
    cols = np.where(arr[top, :, 3] > 40)[0]
    return top, int(cols[0])


def prep(path, box, height):
    """Crop the sprite file to its box, scale to `height`, clip invisible
    alpha against the LANCZOS ringing."""
    s = Image.open(path).crop(box)
    w, h = s.size
    im = s.resize((round(w * height / h), height), Image.LANCZOS)
    a = np.asarray(im).copy()
    a[..., 3][a[..., 3] < 8] = 0
    return a.astype(np.float32)


def load_sprites(pose2_height):
    a1 = prep(*POSE1)                                       # pointing pose
    a2 = prep(SPRITES / "pose2-colorfix.png", POSE2_BOX, pose2_height)
    home1 = HOME2 + sprite_stats(a2)[1] - sprite_stats(a1)[1]
    return a1, a2, home1


def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)


def composite(base, sprite, x_left, head_y, H, W):
    """Paste a sprite whose head top sits at head_y, with x_left the target
    of the sprite's own left edge; clipped at the frame borders."""
    h, w = sprite.shape[:2]
    y_top = head_y - sprite_stats(sprite)[0]
    ys, xs = max(y_top, 0), max(x_left, 0)
    sy, sx = ys - y_top, xs - x_left
    sh, sw = min(h - sy, H - ys), min(w - sx, W - xs)
    if sh <= 0 or sw <= 0:
        return
    region = sprite[sy:sy + sh, sx:sx + sw]
    alpha = region[..., 3:4] / 255.0
    base[ys:ys + sh, xs:xs + sw] = (
        base[ys:ys + sh, xs:xs + sw] * (1 - alpha) + region[..., :3] * alpha
    )


def load_margin_canvas(canvas_dir):
    """The outpainted margin canvases as a stacked (49, Hc, Wc, 3) array."""
    pngs = sorted(Path(canvas_dir).glob("f*.png"))
    return np.stack(
        [np.asarray(Image.open(p).convert("RGB")).astype(np.float32) for p in pngs]
    )


def pan_window(margin_frame, t, margin_w, H, W):
    """One pan frame over the margin canvas: a constant-size window that
    slides right-to-left (sx = margin_w - travel*(1-t)), center-cropped
    vertically, with the canvas's mask boundary softened in-window."""
    xf = TRAVEL * (1 - t)
    sx = round(margin_w - xf)
    win = margin_frame[:, sx:sx + W].copy()
    dh = win.shape[0] - H
    if dh > 0:                          # the canvas is taller: center-crop
        win = win[dh // 2:dh // 2 + H]
    seam = margin_w - sx                # the mask boundary in-window
    if 0 < seam < W:
        a, b = max(seam - 14, 0), min(seam + 14, W)
        band = Image.fromarray(win[:, a:b].astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
        m = np.linspace(0.0, 1.0, b - a, dtype=np.float32)
        wb = np.sin(np.pi * m)[None, :, None]
        win[:, a:b] = win[:, a:b] * (1 - wb) + np.asarray(band, dtype=np.float32) * wb
    return win


def filler_extension(frame, travel, H, W):
    """The canvas-less filler: per-row transport of the scene band that is
    BOTH plain (low edge energy) AND color-matched to the live seam column,
    copied WITHOUT flip (lines keep their direction), then a gentle
    darkening outward."""
    E = travel
    gray = frame.mean(axis=-1)
    gx = np.abs(np.diff(gray, axis=1))
    cands = list(range(30, W - E - 40, 12))
    flat = np.stack([gx[:, x:x + E].mean(axis=1) for x in cands], axis=1)   # (H, C)
    blurred = np.asarray(
        Image.fromarray(frame.astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
    ).astype(np.float32)
    seam_ref = blurred[:, 0:10].mean(axis=1)                                # (H, 3) live edge color
    means = np.stack([blurred[:, x:x + E].mean(axis=1) for x in cands], axis=1)  # (H, C, 3)
    cdist = np.sqrt(((means - seam_ref[:, None, :]) ** 2).sum(axis=-1))     # (H, C)
    score = flat / (flat.max() + 1e-6) + 2.0 * cdist / 441.0
    choice = np.asarray([np.median(score[max(0, y - 30):y + 31].argmin(axis=1)) for y in range(H)])
    ext = np.zeros((H, E, 3), dtype=np.float32)
    for y in range(H):
        sx = 30 + int(choice[y]) * 12
        patch = blurred[y, sx:sx + E]
        gain = np.clip(seam_ref[y].mean() / (patch.mean() + 1e-6), 0.9, 1.1)
        ext[y] = patch * gain
    # melt the per-row patch choices: vertical soften kills the banding
    ext = np.asarray(Image.fromarray(ext.astype(np.uint8)).filter(ImageFilter.GaussianBlur(7))).astype(np.float32)
    ext *= np.linspace(0.93, 1.0, E, dtype=np.float32)[None, :, None]
    return ext


def filler_window(frame, t, travel, H, W):
    """One pan frame over the filler extension of the frame itself."""
    x0 = round(travel * (1 - t))
    E = travel
    ext = filler_extension(frame, travel, H, W)
    canvas = np.concatenate([ext, frame], axis=1)
    win = canvas[:, x0:x0 + W]
    seam = travel - x0
    if seam > 0:
        a, b = max(seam - 26, 0), min(seam + 26, W)
        band = Image.fromarray(win[:, a:b].astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))
        m = np.linspace(0.0, 1.0, b - a, dtype=np.float32)
        wb = np.sin(np.pi * m)[None, :, None]
        win[:, a:b] = win[:, a:b] * (1 - wb) + np.asarray(band, dtype=np.float32) * wb
    return win


def walk_sprites(out, a1, a2, home1, H, W):
    """The two-pose rig: she enters pointing (pose 1) from fully off-frame
    at the pan's speed, and swaps hard to the arms-open pose (pose 2) when
    the line starts; both anchored on the shared hair top so the head does
    not jump."""
    w1 = a1.shape[1]
    for f in range(IN_FROM, out.shape[0]):
        t = smoothstep((f - IN_FROM) / (IN_TO - IN_FROM))
        if f >= SWAP:
            composite(out[f], a2, HOME2, HEAD_Y, H, W)
        else:
            composite(out[f], a1, round(home1 + (1 - t) * (-(w1 - 2) - home1)), HEAD_Y, H, W)


def freeze_and_speak(out):
    """Hold the final frame until the voice ends (2.5 s from the swap)."""
    tail = max(0, SWAP + VOICE_HOLD_FRAMES + 4 - out.shape[0])
    if tail:
        out = np.concatenate([out, np.repeat(out[-1:], tail, axis=0)], axis=0)
    return out


def burn_caption(out, caption, font_path, H, W):
    """English caption during the voice, bottom center with an outline."""
    font = ImageFont.truetype(font_path, 26)
    for f in range(SWAP, len(out)):
        im = Image.fromarray(out[f].astype(np.uint8))
        d = ImageDraw.Draw(im)
        box = d.textbbox((0, 0), caption, font=font)
        x = (W - (box[2] - box[0])) // 2
        y = H - 52
        d.text((x, y), caption, font=font, fill=(255, 255, 255),
               stroke_width=3, stroke_fill=(20, 12, 8))
        out[f] = np.asarray(im).astype(np.float32)


def burn_title(out, title, title_en, title_font_path, sub_font_path, H, W):
    """Dish title, grandmother's recipe book style: script with a flourish
    arc on top, the English translation in brackets below."""
    title_font = ImageFont.truetype(title_font_path, 54)
    try:
        sub_font = ImageFont.truetype(sub_font_path, 19)
    except OSError:
        sub_font = ImageFont.truetype(CAPTION_FONT, 19)
    probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
    tb = probe.textbbox((0, 0), title, font=title_font)
    cx = W // 2
    for i in range(len(out)):
        im = Image.fromarray(out[i].astype(np.uint8))
        d = ImageDraw.Draw(im)
        d.text(((W - (tb[2] - tb[0])) // 2 + 2, 26), title, font=title_font, fill=SHADOW)
        d.text(((W - (tb[2] - tb[0])) // 2, 24), title, font=title_font, fill=CREAM)
        # the flourish: a shallow calligraphic arc under the title
        d.arc([cx - 130, 86, cx + 130, 128], start=25, end=155, fill=CREAM, width=2)
        d.ellipse([cx - 4, 104, cx + 4, 112], fill=CREAM)   # a small jewel at the arc center
        sb = probe.textbbox((0, 0), title_en, font=sub_font)
        d.text(((W - (sb[2] - sb[0])) // 2 + 1, 131), title_en, font=sub_font, fill=SHADOW)
        d.text(((W - (sb[2] - sb[0])) // 2, 130), title_en, font=sub_font, fill=CREAM)
        out[i] = np.asarray(im).astype(np.float32)


def soften_junction(out):
    """Bridge the zoom->pan splice with a 6-frame dissolve anchored to the
    zoom's last frame: the extended scene and its strip appear through a
    cross-fade instead of in one step (director's verdict, 2026-12-24: the
    v19 treatment — a brief veil beats the v21 landing, where the strip's
    dark vignette stays behind the character)."""
    anchor = out[ZOOM_END - 1].copy()       # the last pure zoom frame
    for k, f in enumerate(range(ZOOM_END - 1, ZOOM_END - 1 + JUNCTION_DISSOLVE)):
        w = smoothstep((k + 1) / JUNCTION_DISSOLVE)
        out[f] = anchor * (1 - w) + out[f] * w


def compose(args):
    """The whole offline composition on the parsed CLI args: reads the
    pilot (and the margin canvas), returns the final frame array."""
    frames = iio.imread(args.pilot, index=None).astype(np.float32)
    n, H, W = frames.shape[0], frames.shape[1], frames.shape[2]
    a1, a2, home1 = load_sprites(args.pose2_height)

    margin_frames = None
    if args.margins:
        margin_frames = load_margin_canvas(args.margins)
        print("generated margin canvas:", margin_frames.shape, f"margin {args.margin_w}px")

    # the deterministic pan on the pilot's own tail (the model pan is REJECTED
    # by the director: deformations, re-centering, hallucinated hand): with a
    # generated-margin canvas the window slides over it; otherwise the filler
    # is the per-row transported scene band
    out = frames.copy()
    for f in range(ZOOM_END, min(PAN_END, n - 1) + 1):
        t = smoothstep((f - ZOOM_END) / (PAN_END - ZOOM_END))
        if margin_frames is not None:
            i = f - ZOOM_END
            if i < len(margin_frames):
                out[f] = pan_window(margin_frames[i], t, args.margin_w, H, W)
            continue
        out[f] = filler_window(frames[f], t, TRAVEL, H, W)

    walk_sprites(out, a1, a2, home1, H, W)
    out = freeze_and_speak(out)
    burn_caption(out, args.caption, args.caption_font, H, W)
    burn_title(out, args.title, args.title_en, args.title_font, args.sub_font, H, W)
    if not args.no_junction_dissolve:
        soften_junction(out)
    return out


def mux_voice(out_path, voice_path, frames, fps=FPS, swap=SWAP):
    """Write the silent mp4, then mux the voice delayed to the swap moment
    (-c:v copy: the video is never re-encoded)."""
    silent = out_path.replace(".mp4", ".silent.mp4")
    iio.imwrite(silent, frames.astype(np.uint8), fps=fps)
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    delay_ms = round(swap / fps * 1000)
    subprocess.run(
        [ffmpeg, "-y", "-i", silent, "-i", voice_path, "-map", "0:v", "-map", "1:a",
         "-c:v", "copy", "-c:a", "aac", "-af", f"adelay={delay_ms}|{delay_ms}",
         "-shortest", out_path],
        check=True, capture_output=True,
    )
    return delay_ms


def main(argv=None):
    args = parse_args(argv)
    out = compose(args)
    delay_ms = mux_voice(args.out, args.voice, out)
    print(f"composed: {args.out} ({len(out)} frames = {len(out)/FPS:.2f} s, voice at {delay_ms} ms)")


if __name__ == "__main__":
    main()
