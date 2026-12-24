"""The scripts: each one loads, and the run script's dry run starts nothing.

No other test imports scripts/, so a symbol renamed in pipeline/ would only
show up on the day someone runs a script by hand — for money. Loading every
script here catches that on every push. The scripts keep their work in
main(), behind `if __name__ == "__main__"`, so loading one runs nothing.
"""

import os
import runpy
import subprocess
import sys

import nebius_serverless as ns
import pytest

from pipeline import gpu_utils, settings

SCRIPTS_DIR = settings.ROOT / "scripts"
SCRIPTS = sorted(SCRIPTS_DIR.glob("*.py"))
KEYS = ("NEBIUS_API_KEY", "BUCKET", "HF_TOKEN")


def nothing_goes_live(*args):
    raise AssertionError(f"a script reached the platform while it was only loaded: {args}")


@pytest.mark.parametrize("script", SCRIPTS, ids=lambda path: path.name)
def test_a_script_loads_without_running(script, monkeypatch, tmp_path):
    monkeypatch.chdir(tmp_path)  # from any folder, not the repository's
    monkeypatch.setattr(gpu_utils, "nebius", nothing_goes_live)
    monkeypatch.setattr(gpu_utils, "s3", nothing_goes_live)
    monkeypatch.setattr(ns.Endpoint, "create", nothing_goes_live)
    monkeypatch.setattr(ns.Job, "create", nothing_goes_live)
    for key in KEYS:  # raising=False: on a machine without keys there is nothing to remove
        monkeypatch.delenv(key, raising=False)

    try:
        loaded = runpy.run_path(str(script), run_name="script_under_test")  # not "__main__"
    except ModuleNotFoundError as err:
        # the offline media scripts run via `uv run --with imageio …` overlays
        # by design (numpy/imageio are not in the venv); they import nothing
        # from pipeline/, so there is no rename for this test to catch
        pytest.skip(f"{script.name} runs on a uv overlay: {err}")
    except OSError as err:  # the fonts of the composer are macOS system ones
        pytest.skip(f"{script.name} needs the machine's system assets: {err}")

    assert callable(loaded["main"])
    assert list(tmp_path.iterdir()) == []  # and it wrote nothing


def test_the_run_script_dry_run_starts_nothing(tmp_path):
    """scripts/batch_100.py without --live: the records are found, the flow is described."""
    env = {key: value for key, value in os.environ.items() if key not in KEYS}
    env["PYTHON_DOTENV_DISABLED"] = "1"  # not even the local .env: as on a machine without keys

    done = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / "batch_100.py"), "--records", "041"],
        cwd=tmp_path,
        env=env,
        capture_output=True,
        text=True,
    )

    assert done.returncode == 0, done.stderr
    assert "DRY RUN: 1 records, nothing started, no cost." in done.stdout
    assert list(tmp_path.iterdir()) == []  # and it wrote nothing
