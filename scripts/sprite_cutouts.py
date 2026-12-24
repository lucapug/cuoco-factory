"""Rebuild the nonna's two sprite cutouts — the recipe-independent video
assets the composer eats, stored in casting/sprites/ — from their sources:

  1. rembg u2net on the anchor (repo)      -> anchor-cutout.png   (pose 2 base)
  2. rembg u2net on the ChatGPT pose (refs)-> pose1-cutout.png    (pose 1 base)
  3. keep-largest component on both        -> pose1-clean.png / pose2-clean.png
  4. pose 1 color-fix: pan zones killed by color distance (<62) from the pan
     core sample, RGB zeroed where alpha==0, keep-largest -> pose1-colorfix.png
  5. pose 2 color-fix: same recipe on the anchor's pan zone -> pose2-colorfix.png
  6. pose 1 targeted kill of the pan arc fused to her hair (dist<80) +
     keep-largest -> pose1-clean2.png  (the file the composer eats)

Deterministic: rembg u2net on CPU + fixed color thresholds. Never use
geometric erase boxes on intertwined content (they ate fingers and the hair
bun — see handoff § 23 dic); RGB is zeroed only where alpha==0 and the
composer clips alpha<8 against LANCZOS ringing.

Hygiene rule (director, 2026-12-24): direct external-model products (the
ChatGPT pose image itself, cited in its filename) stay OUT of the repo;
our deterministic elaborations built FROM them are ours — the two final
sprites land in casting/sprites/. Intermediary stages stay in refs
(cuoco-factory-refs/capstone-parte4/), regenerable at will.
"""

from pathlib import Path

import numpy as np
from PIL import Image
from scipy import ndimage

REPO = Path("/Users/lucapug/coding/cuoco-factory")
SPRITES = REPO / "casting" / "sprites"
REFS = Path("/Users/lucapug/coding/cuoco-factory-refs/capstone-parte4")
ANCHOR = REPO / "casting" / "anchor" / "anchor-open.png"
CHATGPT_POSE = Path("/Users/lucapug/coding/cuoco-factory-refs/nonna-pose-pointing-chatgpt.png")


def pan_color(src, y, x):
    return src[y, x, :3].astype(np.float32)


def kill_by_color(src, zone, sample, thresh):
    x0, x1, y0, y1 = zone
    region = src[y0:y1, x0:x1]
    dist = np.sqrt(((region[..., :3].astype(np.float32) - sample) ** 2).sum(axis=-1))
    region[..., 3][dist < thresh] = 0
    src[y0:y1, x0:x1] = region


def zero_rgb_outside_alpha(src):
    hole = src[..., 3] == 0
    src[..., :3][hole] = 0


def keep_largest(src):
    mask = src[..., 3] > 40
    labels, n = ndimage.label(mask)
    if n > 1:
        sizes = ndimage.sum_labels(mask, labels, range(1, n + 1))
        keep = int(np.argmax(sizes)) + 1
        src[..., 3][labels != keep] = 0
        src[..., :3][labels != keep] = 0
    return n


def save(src, name, repo=False):
    where = SPRITES if repo else REFS
    where.parent.mkdir(parents=True, exist_ok=True)
    where.mkdir(parents=True, exist_ok=True)
    Image.fromarray(src).save(where / name)
    print("saved", where / name)


def rembg_cutout(source, out_name):
    from rembg import new_session, remove
    im = Image.open(source).convert("RGB")
    session = new_session("u2net")
    out = remove(im, session=session)
    out.save(REFS / out_name)
    print(f"rembg {source.name} -> {out_name}", out.size, out.mode)


def main():
    REFS.mkdir(parents=True, exist_ok=True)
    SPRITES.mkdir(parents=True, exist_ok=True)

    # 1-2. subject isolation
    rembg_cutout(ANCHOR, "anchor-cutout.png")
    rembg_cutout(CHATGPT_POSE, "pose1-cutout.png")

    # 3. keep the largest component on both
    for src_name, dst_name in [("pose1-cutout.png", "pose1-clean.png"),
                               ("anchor-cutout.png", "pose2-clean.png")]:
        src = np.asarray(Image.open(REFS / src_name)).copy()
        mask = src[..., 3] > 40
        labels, n = ndimage.label(mask)
        if n > 1:
            sizes = ndimage.sum_labels(mask, labels, range(1, n + 1))
            keep = int(np.argmax(sizes)) + 1
            src[..., 3][labels != keep] = 0
        Image.fromarray(src).save(REFS / dst_name)
        print(dst_name, "components:", n, "- kept the largest")

    # 4. pose 1 color-fix: top-left pan + top-right pair
    src = np.asarray(Image.open(REFS / "pose1-clean.png")).copy()
    sample = pan_color(src, 250, 200)
    for zone in [(60, 420, 60, 420), (850, 1200, 120, 420)]:
        kill_by_color(src, zone, sample, 62)
    zero_rgb_outside_alpha(src)
    n = keep_largest(src)
    save(src, "pose1-colorfix.png")
    print("pose1-colorfix components before cleanup:", n)

    # 5. pose 2 color-fix: the anchor's pan zone only
    src = np.asarray(Image.open(REFS / "anchor-cutout.png")).copy()
    sample = pan_color(src, 200, 250)
    kill_by_color(src, (100, 460, 78, 460), sample, 62)
    zero_rgb_outside_alpha(src)
    n = keep_largest(src)
    save(src, "pose2-colorfix.png", repo=True)
    print("pose2-colorfix components:", n)

    # 6. pose 1: kill the pan arc fused to her left hairline, keep-largest
    src = np.asarray(Image.open(REFS / "pose1-colorfix.png")).copy()
    sample = pan_color(src, 250, 200)
    kill_by_color(src, (285, 370, 130, 260), sample, 80)   # zone given as (x0,x1,y0,y1)
    zero_rgb_outside_alpha(src)
    keep_largest(src)
    save(src, "pose1-clean2.png", repo=True)


if __name__ == "__main__":
    main()
