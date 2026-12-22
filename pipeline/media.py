"""Media clients for the Il Cuoco pipeline.

Adapted from the course repo (02-multi-agent-media-workflows/code/gen.py, MIT,
DataTalksClub "Production AI Agents for Generative Media"): the ImageGenerator
gains explicit seed / steps / guidance / negative_prompt (factory rule 1: Sana
ignores negations in the prompt, so they live in negative_prompt), a seed per
call for the options of a batch, and every asset is written into a per-run
media folder. The VideoGenerator is kept as in
the course for the future clip step.
"""

import base64
import hashlib
import io
import random
import string
from datetime import datetime
from pathlib import Path

import requests
from PIL import Image


def base64_decode(b64: str) -> Image.Image:
    png = base64.b64decode(b64)
    return Image.open(io.BytesIO(png))


def save_image(image: Image, filename: str) -> str:
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    image.save(path)
    return str(path)


def save_video(video: bytes, filename: str) -> str:
    path = Path(filename)
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(video)
    return str(path)


def file_sha256(path: str | Path) -> str:
    """A file's fingerprint: what a resume checks to know a rendered option
    is still the file it was (course lesson 3.2)."""
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def png_opens(path: str | Path) -> bool:
    """Whether a PNG file is whole. A process killed mid-write leaves half a
    file behind: it has the name of an option and none of its content, and
    must be rendered again rather than adopted."""
    try:
        with Image.open(path) as image:
            image.load()
        return True
    except (OSError, ValueError):  # no file, half a file, or not an image
        return False


def generate_filename(out_dir: str | Path, prefix: str = "sana", ext: str = "png") -> str:
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    rand = "".join(random.choices(string.ascii_lowercase + string.digits, k=3))
    return str(Path(out_dir) / f"{prefix}_{ts}_{rand}.{ext}")


class ImageGenerator:
    def __init__(
        self,
        endpoint: str,
        model: str,
        token: str | None = None,
        size: str = "1024x1024",
        seed: int = 7,
        steps: int = 20,
        guidance: float | None = 4.5,
        negative_prompt: str | None = None,
        out_dir: str | Path = "out",
    ):
        self.endpoint = endpoint
        self.model = model
        self.token = token
        self.size = size
        self.seed = seed
        self.steps = steps
        self.guidance = guidance
        self.negative_prompt = negative_prompt
        self.out_dir = out_dir

    def generate_image(self, prompt: str, seed: int | None = None) -> Image.Image:
        request_data = {
            "model": self.model,
            "prompt": prompt,
            "size": self.size,
            "seed": self.seed if seed is None else seed,
            "response_format": "b64_json",
            "num_inference_steps": self.steps,
        }
        if self.guidance is not None:
            request_data["guidance_scale"] = self.guidance
        if self.negative_prompt:
            request_data["negative_prompt"] = self.negative_prompt

        response = requests.post(
            f"{self.endpoint}/v1/images/generations",
            headers={"Authorization": f"Bearer {self.token}"} if self.token else {},
            json=request_data,
        )
        response.raise_for_status()
        response_json = response.json()

        b64 = response_json["data"][0]["b64_json"]
        return base64_decode(b64)

    def generate_image_tool(self, prompt: str, prefix: str = "sana", seed: int | None = None) -> str:
        """Generate an illustration and save it, return the path.

        seed is this image's own seed; without it, the generator's is used.
        """
        png = self.generate_image(prompt, seed=seed)
        filename = generate_filename(self.out_dir, prefix=prefix)
        return save_image(png, filename)


def video_size(image_path: str, area: int = 640 * 480) -> str:
    # Keep the image's aspect ratio at about the same pixel count as 640x480.
    # Wan needs width and height divisible by 16.
    width, height = Image.open(image_path).size
    scale = (area / (width * height)) ** 0.5
    w = round(width * scale / 16) * 16
    h = round(height * scale / 16) * 16
    return f"{w}x{h}"


class VideoGenerator:
    def __init__(self, endpoint: str, model: str, token: str | None = None, out_dir: str | Path = "out"):
        self.endpoint = endpoint
        self.model = model
        self.token = token
        self.out_dir = out_dir

    def generate_video(self, prompt: str, image_path: str, duration: float, fps: int) -> bytes:
        # Wan needs num_frames = 4k + 1 (e.g. 49, 81)
        num_frames = round(duration * fps / 4) * 4 + 1
        request_data = {
            "model": self.model,
            "prompt": prompt,
            "size": video_size(image_path),
            "num_frames": str(num_frames),
            "fps": str(fps),
            "num_inference_steps": "20",
            "guidance_scale": "1.0",
            "guidance_scale_2": "1.0",
            "flow_shift": "12.0",
            "boundary_ratio": "0.875",
            "seed": "7",
        }

        image_bytes = Path(image_path).read_bytes()

        response = requests.post(
            f"{self.endpoint}/v1/videos/sync",
            headers={"Authorization": f"Bearer {self.token}"} if self.token else {},
            data=request_data,
            files={"input_reference": ("frame.png", image_bytes, "image/png")},
            timeout=1800,
        )
        response.raise_for_status()

        return response.content

    def generate_video_tool(
        self, prompt: str, image_path: str, duration: float = 5.0, fps: int = 16
    ) -> str:
        """
        Animate an image into a short clip and save it, return the path.
        The image becomes the first frame of the video.
        duration is the clip length in seconds (keep it at 5 or less),
        fps is frames per second (16 by default).
        """
        mp4 = self.generate_video(prompt, image_path, duration, fps)
        filename = generate_filename(self.out_dir, prefix="wan", ext="mp4")
        return save_video(mp4, filename)
