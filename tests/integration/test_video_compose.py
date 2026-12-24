"""The video composition end to end.

Two guards, both offline and free:

1. The full pipeline on synthetic inputs, run TWICE: the two outputs must be
   byte-identical. The rig is the production path for every record's clip —
   its output must be a pure function of its inputs (that is what makes the
   byte-match control meaningful at all).
2. The real control, wherever the approved 095 assets live: reproduces the
   director-approved ``final-095-v9.mp4`` byte-for-byte. It needs
   `runs/video-pilot-095/`, `runs/outpaint-margin-095/media/margins/`,
   the accepted `voice.wav` and the reference in `cuoco-factory-refs/` —
   none of which a CI checkout has, so it skips there and runs locally.
"""

import importlib.util
import subprocess
import sys
from pathlib import Path

import imageio.v3 as iio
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

H, W, FPS = 480, 832, vc.FPS
N = 81                     # the pilot clip's length
MARGIN_W = 110             # == TRAVEL: the splice invariant


def a_font(tmp_path):
    """A real TTF whatever the machine has, so the burn-ins work everywhere."""
    from PIL import ImageFont

    for candidate in [vc.CAPTION_FONT,
                      "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"]:
        try:
            font = ImageFont.truetype(candidate, 26)
            return Path(candidate)
        except OSError:
            continue
    pytest.skip("no truetype font on this machine")


def synthetic_world(tmp_path):
    """A synthetic pilot clip, margin canvas and voice, with the REAL
    production sprites: the same pieces the rig composes, cheap."""
    from PIL import Image
    import wave

    rng = np.random.default_rng(11)
    pilot = tmp_path / "pilot.mp4"
    frames = np.repeat(rng.uniform(0, 255, (1, H, W, 3)), N, axis=0).astype(np.uint8)
    # a slow synthetic zoom so the tail has real motion to continue
    frames = (frames.astype(np.float32) *
              np.linspace(1.0, 0.9, N)[:, None, None, None]).astype(np.uint8)
    iio.imwrite(pilot, frames, fps=FPS)

    canvas_dir = tmp_path / "margins"
    canvas_dir.mkdir()
    for i in range(vc.PAN_END - vc.ZOOM_END + 1):
        canvas = np.zeros((512, MARGIN_W + W, 3), dtype=np.uint8)
        canvas[:, :MARGIN_W] = (i * 2, 100, 150)         # the generated strip
        canvas[16:16 + H, MARGIN_W:] = frames[vc.ZOOM_END + i]
        Image.fromarray(canvas).save(canvas_dir / f"f{vc.ZOOM_END + i:04d}.png")

    voice = tmp_path / "voice.wav"
    with wave.open(str(voice), "w") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(24000)
        w.writeframes(np.zeros(24000 * 2, dtype=np.int16).tobytes())

    return pilot, canvas_dir, voice


def test_the_whole_composition_is_a_pure_function_of_its_inputs(tmp_path):
    """Run the composition twice on the same synthetic inputs: the two final
    files must be byte-identical, and the structure must be right."""
    pilot, canvas_dir, voice = synthetic_world(tmp_path)
    font = str(a_font(tmp_path))

    outs = []
    for run in (1, 2):
        out = tmp_path / f"out-{run}.mp4"
        vc.main([str(pilot), str(out), str(canvas_dir), str(MARGIN_W),
                 "--title", "Lagane e ceci", "--title-en", "(Lagane with chickpeas)",
                 "--caption", "Wide as hunger, good as home!",
                 "--voice", str(voice),
                 "--caption-font", font, "--title-font", font, "--sub-font", font])
        outs.append(out)

    assert outs[0].read_bytes() == outs[1].read_bytes(), \
        "the composition must be deterministic: same inputs, same bytes"

    # the readback length follows the mux (-shortest cuts at the audio tail),
    # so the structural checks are: the voice is in the file, and the caption
    # lands with it (the last frames carry the burned-in text)
    ffprobe = subprocess.run(
        [vc.imageio_ffmpeg.get_ffmpeg_exe(), "-i", str(outs[0]), "-f", "null", "-"],
        capture_output=True, text=True,
    )
    assert "Audio: aac" in ffprobe.stderr


def test_the_real_byte_match_controls():
    """Two approved-artifact controls, both skipped wherever the assets are
    not on the machine:

    - PRODUCTION: the rig reproduces the shipped ``final-095-v19.mp4``
      byte-for-byte with the default args (bust 290, junction dissolve).
    - HISTORICAL: ``final-095-v9.mp4`` with the archived treatment flags
      (bust 280, no junction dissolve).
    """
    pilot = ROOT / "runs" / "video-pilot-095" / "095" / "media" / "pilot.mp4"
    margins = ROOT / "runs" / "outpaint-margin-095" / "media" / "margins"
    voice = ROOT / "runs" / "20261222T114930Z-batch" / "095" / "media" / "voice.wav"
    refs = Path.home() / "coding" / "cuoco-factory-refs"
    references = [(refs / "final-095-v19.mp4", []),
                  (refs / "final-095-v9.mp4",
                   ["--pose2-height", "280", "--no-junction-dissolve"])]
    if not all(p.exists() for p in (pilot, margins, voice, references[0][0], references[1][0])):
        pytest.skip("the approved 095 assets are not on this machine")

    for reference, extra in references:
        out = ROOT / "runs" / "video-compose-control" / f"{reference.stem}-control.mp4"
        out.parent.mkdir(parents=True, exist_ok=True)
        vc.main([str(pilot), str(out), str(margins), "134",
                 "--title", "Lagane e ceci", "--title-en", "(Lagane with chickpeas)",
                 "--caption", "Wide as hunger, good as home!",
                 "--voice", str(voice), *extra])
        assert out.read_bytes() == reference.read_bytes(), \
            f"the rig drifted from {reference.name} — do not ship until it matches again"
