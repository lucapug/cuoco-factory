"""The voice Job scripts are generated code: a rotten interpolation only
shows up live, where a Job costs money (2026-12-22: {prompt!r} survived the
rename to `reference` and two Jobs died on it, 4 minutes each). These tests
run the script generation offline, against a captured run_python."""

import json

from pipeline.jobs import openweights_tts as tts


def test_group_script_interpolates_reference_lines_and_out(monkeypatch, tmp_path):
    captured = {}
    monkeypatch.setattr(tts, "fresh_venv", lambda name, pkgs: f"venv-{name}")

    def fake_run_python(py, script, timeout_s=None):
        captured["script"] = script
        (tmp_path / "latency.json").write_text(json.dumps({"095": 2.0}))

    monkeypatch.setattr(tts, "run_python", fake_run_python)

    metrics = tts.generate_chatterbox_many(
        [{"id": "095", "text": "Le lagane sono larghe e piatte"}],
        tmp_path,
        reference="/data/cuoco/voice/references/nonna.wav",
        exaggeration=0.7,
    )

    script = captured["script"]
    assert "audio_prompt_path='/data/cuoco/voice/references/nonna.wav'" in script
    assert "exaggeration=0.7" in script
    assert "095" in script and "Le lagane sono larghe e piatte" in script
    assert str(tmp_path) in script
    # no template placeholder may survive into the script the Job will run
    assert "{prompt" not in script
    assert "{exaggeration" not in script
    assert "{lines_json" not in script
    # no bare driver-side name may leak into the script: the Job died once on
    # `(out / "latency.json")` after the audio had already been synthesized
    assert "(out /" not in script
    assert "with open('/data" in script or str(tmp_path / "latency.json") in script
    assert metrics == {"095": 2.0}
