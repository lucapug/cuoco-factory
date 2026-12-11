"""The paths the pipeline reaches for at run time.

The code and the files it needs live in different folders of the repository
(the Job scripts in pipeline/jobs, the voice reference in assets, the records
in data), so a file moved without its path updated would only show up on a
paid run. These checks make it show up here — and the Job tool refuses to
submit anything when an input is missing.
"""

import pytest

from pipeline import gpu_tools, settings


def nothing_is_uploaded(*args):
    raise AssertionError(f"a Job was being prepared: s3 {args}")


def test_the_job_scripts_are_where_the_tools_look():
    assert (gpu_tools.JOBS_DIR / "openweights_tts.py").is_file()
    assert (gpu_tools.JOBS_DIR / "job_gen.py").is_file()


def test_the_voice_reference_is_where_settings_look():
    assert settings.VOICE_REFERENCE.is_file()
    assert settings.VOICE_REFERENCE.name == "nonna-ref.wav"


def test_the_records_are_where_the_drivers_look():
    assert (settings.ROOT / "data" / "recipes_100.csv").is_file()


def test_a_missing_job_script_stops_before_anything_is_submitted(monkeypatch, tmp_path):
    monkeypatch.setattr(gpu_tools, "JOBS_DIR", tmp_path)  # no script in here
    monkeypatch.setattr(gpu_tools, "s3", nothing_is_uploaded)

    with pytest.raises(FileNotFoundError, match="TTS script"):
        gpu_tools.run_voice_job("La nonna non sbaglia mai!", "test-run", tmp_path / "media")


def test_a_missing_voice_reference_stops_before_anything_is_submitted(monkeypatch, tmp_path):
    monkeypatch.setattr(settings, "VOICE_REFERENCE", tmp_path / "nowhere.wav")
    monkeypatch.setattr(gpu_tools, "s3", nothing_is_uploaded)

    with pytest.raises(FileNotFoundError, match="voice reference"):
        gpu_tools.run_voice_job("La nonna non sbaglia mai!", "test-run", tmp_path / "media")
