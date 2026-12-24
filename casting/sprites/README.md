# The grandmother's two sprites (video rig)

`pose1-clean2.png` (pointing pose) and `pose2-colorfix.png` (arms-open,
anchor pose) are the compositing sprites the video rig eats —
`scripts/video_compose.py` and every future record's clip. They are
deterministic elaborations built by `scripts/sprite_cutouts.py` (rembg
u2net → keep-largest → color-distance pan removal → targeted arc kill);
rebuilt with:

    uv run --with rembg --with onnxruntime --with numpy --with scipy \
        --with pillow python scripts/sprite_cutouts.py

Provenance: pose 1 is a **pose transfer from the anchor with an external
image model (ChatGPT)**; identity is held by the anchor; the ChatGPT source
image itself lives outside the repo (MIT hygiene — direct external-model
products stay out) in `~/coding/cuoco-factory-refs/nonna-pose-pointing-
chatgpt.png`. These cutouts are OUR processing of it (documented, then
director-approved 2026-12-23), so they belong here. Intermediary stages of
the pipeline also live in refs (`capstone-parte4/`), regenerable at will.

The crop boxes and sprite heights in `video_compose.py` are calibrated on
these exact files — do not retune them per recipe.
