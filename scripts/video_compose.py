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

SPRITES = Path(__file__).resolve().parent.parent / "casting" / "sprites"

# the two poses are THE GRANDMOTHER (recipe-independent sprite assets in the
# repo, rebuilt by scripts/sprite_cutouts.py); the crop boxes are calibrated
# on those exact files — do not retune per recipe
POSE1 = (SPRITES / "pose1-clean2.png", (300, 60, 1165, 1254), 383)   # pointing
POSE2_BOX = (110, 78, 910, 748)                                     # arms-open
HEAD_Y, HOME2 = 190, 8

FPS = 16
ZOOM_END, PAN_END, TRAVEL = 32, 80, 110   # the digital pan on the pilot's own tail
IN_FROM, IN_TO, SWAP = 36, 64, 66


def parse_args():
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
    return p.parse_args()


def sprite_stats(arr):
    rows = np.where(arr[..., 3] > 40)[0]
    top = int(rows[0])
    cols = np.where(arr[top, :, 3] > 40)[0]
    return top, int(cols[0])


def prep(path, box, height):
    s = Image.open(path).crop(box)
    w, h = s.size
    im = s.resize((round(w * height / h), height), Image.LANCZOS)
    a = np.asarray(im).copy()
    a[..., 3][a[..., 3] < 8] = 0
    return a.astype(np.float32)


args = parse_args()
a1 = prep(*POSE1)                                       # pointing pose
a2 = prep(SPRITES / "pose2-colorfix.png", POSE2_BOX, args.pose2_height)
HOME1 = HOME2 + sprite_stats(a2)[1] - sprite_stats(a1)[1]

frames = iio.imread(args.pilot, index=None).astype(np.float32)
n, H, W = frames.shape[0], frames.shape[1], frames.shape[2]
E = TRAVEL
MARGIN_CANVAS = args.margins
MARGIN_W = args.margin_w

def smoothstep(t):
    t = np.clip(t, 0.0, 1.0)
    return t * t * (3 - 2 * t)

def composite(base, sprite, x_left):
    h, w = sprite.shape[:2]
    y_top = HEAD_Y - sprite_stats(sprite)[0]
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

W1 = a1.shape[1]

# the deterministic pan on the pilot's own tail (the model pan is REJECTED by
# the director: deformations, re-centering, hallucinated hand): with a
# generated-margin canvas the window slides over it; otherwise the filler is
# the per-row transported scene band
margin_frames = None
if MARGIN_CANVAS:
    pngs = sorted(Path(MARGIN_CANVAS).glob("f*.png"))
    margin_frames = np.stack(
        [np.asarray(Image.open(p).convert("RGB")).astype(np.float32) for p in pngs]
    )
    print("generated margin canvas:", margin_frames.shape, f"margin {MARGIN_W}px")

out = frames.copy()
for f in range(ZOOM_END, min(PAN_END, n - 1) + 1):
    t = smoothstep((f - ZOOM_END) / (PAN_END - ZOOM_END))
    xf = TRAVEL * (1 - t)
    if margin_frames is not None:
        i = f - ZOOM_END
        if i < len(margin_frames):
            sx = round(MARGIN_W - xf)
            win = margin_frames[i][:, sx:sx + W].copy()
            dh = win.shape[0] - H
            if dh > 0:                          # the canvas is taller: center-crop
                win = win[dh // 2:dh // 2 + H]
            seam = MARGIN_W - sx                # the mask boundary in-window
            if 0 < seam < W:
                a, b = max(seam - 14, 0), min(seam + 14, W)
                band = Image.fromarray(win[:, a:b].astype(np.uint8)).filter(ImageFilter.GaussianBlur(6))
                m = np.linspace(0.0, 1.0, b - a, dtype=np.float32)
                wb = np.sin(np.pi * m)[None, :, None]
                win[:, a:b] = win[:, a:b] * (1 - wb) + np.asarray(band, dtype=np.float32) * wb
            out[f] = win
        continue
    x0 = round(xf)
    # filler = per-row transport of the scene band that is BOTH plain (low
    # edge energy) AND color-matched to the live seam column, copied WITHOUT
    # flip (lines keep their direction), then a gentle darkening outward
    gray = frames[f].mean(axis=-1)
    gx = np.abs(np.diff(gray, axis=1))
    cands = list(range(30, W - E - 40, 12))
    flat = np.stack([gx[:, x:x + E].mean(axis=1) for x in cands], axis=1)   # (H, C)
    blurred = np.asarray(
        Image.fromarray(frames[f].astype(np.uint8)).filter(ImageFilter.GaussianBlur(10))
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
    canvas = np.concatenate([ext, frames[f]], axis=1)
    win = canvas[:, x0:x0 + W]
    seam = TRAVEL - x0
    if seam > 0:
        a, b = max(seam - 26, 0), min(seam + 26, W)
        band = Image.fromarray(win[:, a:b].astype(np.uint8)).filter(ImageFilter.GaussianBlur(9))
        m = np.linspace(0.0, 1.0, b - a, dtype=np.float32)
        wb = np.sin(np.pi * m)[None, :, None]
        win[:, a:b] = win[:, a:b] * (1 - wb) + np.asarray(band, dtype=np.float32) * wb
    out[f] = win

for f in range(IN_FROM, n):
    t = smoothstep((f - IN_FROM) / (IN_TO - IN_FROM))
    if f >= SWAP:
        composite(out[f], a2, HOME2)
    else:
        composite(out[f], a1, round(HOME1 + (1 - t) * (-(W1 - 2) - HOME1)))

# freeze-and-speak: hold the final frame until the voice ends (2.5 s from SWAP)
voice_frames = round(2.5 * FPS)
tail = max(0, SWAP + voice_frames + 4 - n)
if tail:
    out = np.concatenate([out, np.repeat(out[-1:], tail, axis=0)], axis=0)

# English caption during the voice, bottom center with an outline
font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 26)
for f in range(SWAP, len(out)):
    im = Image.fromarray(out[f].astype(np.uint8))
    d = ImageDraw.Draw(im)
    box = d.textbbox((0, 0), args.caption, font=font)
    x = (W - (box[2] - box[0])) // 2
    y = H - 52
    d.text((x, y), args.caption, font=font, fill=(255, 255, 255),
           stroke_width=3, stroke_fill=(20, 12, 8))
    out[f] = np.asarray(im).astype(np.float32)

# dish title, grandmother's recipe book style: script with flourishes on top
TITLE_FONT = ImageFont.truetype("/System/Library/Fonts/SnellRoundhand.ttc", 54)
try:
    SUB_FONT = ImageFont.truetype("/System/Library/Fonts/Supplemental/Georgia Italic.ttf", 19)
except OSError:
    SUB_FONT = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 19)
CREAM, SHADOW = (244, 232, 205), (24, 16, 10)
probe = ImageDraw.Draw(Image.new("RGB", (8, 8)))
tb = probe.textbbox((0, 0), args.title, font=TITLE_FONT)
cx = W // 2
for i in range(len(out)):
    im = Image.fromarray(out[i].astype(np.uint8))
    d = ImageDraw.Draw(im)
    d.text(((W - (tb[2] - tb[0])) // 2 + 2, 26), args.title, font=TITLE_FONT, fill=SHADOW)
    d.text(((W - (tb[2] - tb[0])) // 2, 24), args.title, font=TITLE_FONT, fill=CREAM)
    # the flourish: a shallow calligraphic arc under the title
    d.arc([cx - 130, 86, cx + 130, 128], start=25, end=155, fill=CREAM, width=2)
    d.ellipse([cx - 4, 104, cx + 4, 112], fill=CREAM)   # a small jewel at the arc center
    sb = probe.textbbox((0, 0), args.title_en, font=SUB_FONT)
    d.text(((W - (sb[2] - sb[0])) // 2 + 1, 131), args.title_en, font=SUB_FONT, fill=SHADOW)
    d.text(((W - (sb[2] - sb[0])) // 2, 130), args.title_en, font=SUB_FONT, fill=CREAM)
    out[i] = np.asarray(im).astype(np.float32)

silent = args.out.replace(".mp4", ".silent.mp4")
iio.imwrite(silent, out.astype(np.uint8), fps=FPS)

# mux the voice, delayed to the swap moment
ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
delay_ms = round(SWAP / FPS * 1000)
subprocess.run(
    [ffmpeg, "-y", "-i", silent, "-i", args.voice, "-map", "0:v", "-map", "1:a",
     "-c:v", "copy", "-c:a", "aac", "-af", f"adelay={delay_ms}|{delay_ms}",
     "-shortest", args.out],
    check=True, capture_output=True,
)
print(f"composed: {args.out} ({len(out)} frames = {len(out)/FPS:.2f} s, voice at {delay_ms} ms)")
