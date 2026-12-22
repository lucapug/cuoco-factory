"""The GPU tools the media agent calls: a Sana Endpoint for the dish, a Job for the voice.

The agent decides WHEN to start and stop the Endpoint (the 2.3 pattern); our
code decides everything else — image, GPU, disk, token, and the seeds of a
dish batch (the course's options pattern: several candidates, the judge
picks). The voice line runs as a spot Job on the Module 1 worker image, the
2.3 Job pattern: our code injects a script from pipeline/jobs + a
request.json, the Job writes into the bucket and stops by itself, and we
copy the result back.
"""

import json
import os
import time
from datetime import datetime, timezone
from pathlib import Path

import nebius_serverless as ns
from pydantic_ai import ModelRetry, RunContext

from pipeline import settings
from pipeline.gpu_utils import add_cost, s3, spot_rate
from pipeline.media import ImageGenerator, file_sha256
from pipeline.recipe_card import Card, Dish, gate_speech

# USD per hour, GPU only: the pins, read from the spot API on 2026-12-11
# (factory rule 5: the spot price fluctuates every day — the public endpoint
# is https://api.nebius.cloud/billing/v1alpha1/spot-price: 2.19 on the 11th,
# 2.276 on the 19th, 1.90 on the 21st of December 2026). A live run calls
# refresh_prices() first, and the trace says which price it used.
# 2026-12-09: L40S spot has no capacity in eu-north1 (an Endpoint went
# STARTING -> STOPPED twice), so the skeleton runs on H100 spot.
ENDPOINT_PRICE = 2.189  # H100 spot, spot API 2026-12-11 (eu-north1)
JOB_PRICE = 2.189  # H100 spot, spot API 2026-12-11 (eu-north1)

PRICES = {"source": "pinned", "usd_per_hour": ENDPOINT_PRICE, "read_at": None}


def refresh_prices() -> dict:
    """Price this run's GPU time with today's H100 spot rate, read live. If
    the rate can't be read, the pinned values stand and the trace says so:
    the price of a run is never a silent assumption."""
    global ENDPOINT_PRICE, JOB_PRICE
    rate = spot_rate()
    if rate is not None:
        ENDPOINT_PRICE = JOB_PRICE = rate
    PRICES.update(
        {
            "source": "live" if rate is not None else "pinned",
            "usd_per_hour": ENDPOINT_PRICE,
            "read_at": datetime.now(timezone.utc).isoformat(),
        }
    )
    print(f"H100 spot: {ENDPOINT_PRICE} USD/h ({PRICES['source']})")
    return dict(PRICES)

endpoints = {}  # model -> ns.Endpoint, every Endpoint this run created
running_since = {}  # model -> when it last started, for its cost
platforms = {}  # model -> the platform its Endpoint actually landed on
jobs = []  # every Job this run created

# Every deviation from the planned GPU setup, for the trace: in production a
# silent fallback is a hidden variable. Format: {event, requested, actual,
# reason, at}.
GPU_EVENTS = []


def gpu_event(event: str, requested: str, actual: str, reason: str) -> None:
    GPU_EVENTS.append(
        {
            "event": event,
            "requested": requested,
            "actual": actual,
            "reason": reason,
            "at": datetime.now(timezone.utc).isoformat(),
        }
    )


def gpu_platform(kind: str, resource_id: str) -> str:
    """The platform a running Endpoint or Job actually landed on, via the CLI."""
    from pipeline.gpu_utils import nebius

    if kind == "endpoint":
        info = nebius("ai", "endpoint", "get", "--id", resource_id)
    else:
        info = nebius("ai", "job", "get", "--id", resource_id)
    platform = info.get("spec", {}).get("platform", "?")
    if isinstance(platform, dict):  # some API shapes nest the instance id
        platform = platform.get("computeInstanceId", "?")
    return platform or "?"


# --- the dish endpoint --------------------------------------------------------


def endpoint_state(endpoint_id: str) -> str:
    """The Endpoint's state right now, straight from the CLI.

    ns.Endpoint only refreshes its status on wait(); a preempted Endpoint keeps
    answering 404 on the probe while its state is already STOPPED — polling the
    CLI lets us give up immediately instead of spinning for the whole timeout.
    """
    from pipeline.gpu_utils import nebius

    return nebius("ai", "endpoint", "get", "--id", endpoint_id).get("status", {}).get(
        "state", "?"
    )


POLL_EVERY_S = 20
START_TIMEOUT_S = 30 * 60


def start_dish_endpoint() -> str:
    """
    Start the GPU endpoint for the dish illustrator and wait until it's ready.
    It takes several minutes. A running endpoint is reused. On a spot
    preemption the endpoint stops by itself: we bill its time and start a
    fresh one (at most two attempts).
    """
    for attempt in (1, 2):
        endpoint = endpoints.get("sana")
        if endpoint is None:
            name = f"agent-sana-{datetime.now():%Y%m%d-%H%M%S}"
            endpoint_env = {"HF_TOKEN": settings.HF_TOKEN} if settings.HF_TOKEN else {}
            endpoint = ns.Endpoint(
                name=name,
                image=settings.SANA_ENDPOINT_IMAGE,
                port=8000,
                gpu="h100",  # the proposal targets L40S, but L40S spot has no capacity today
                pricing="spot",  # cheaper, but Nebius can take the GPU back: then it stops
                disk="500Gi",
                shm="16Gi",
                env=endpoint_env,
            ).create()  # token auth: the library makes the token, the agent never sees it
            endpoints["sana"] = endpoint
            running_since["sana"] = time.monotonic()
            print(f"Created {name}: {endpoint.id}")
        elif "sana" not in running_since:
            endpoint.start()  # this run stopped it: start it again
            running_since["sana"] = time.monotonic()

        # Poll the CLI: RUNNING means the container started. Preempted or failed
        # Endpoints are detected here instead of spinning on a dead probe.
        deadline = time.monotonic() + START_TIMEOUT_S
        while time.monotonic() < deadline:
            state = endpoint_state(endpoint.id)
            if state not in {"PROVISIONING", "STARTING", "IMAGE_PULLING"}:
                break
            time.sleep(POLL_EVERY_S)

        if state == "RUNNING":
            # The container is up. Ready when it answers on /v1/models
            endpoint.wait("30m", probe="/v1/models")
            if endpoint.status == "RUNNING":
                platforms["sana"] = gpu_platform("endpoint", endpoint.id)
                if settings.DISH_GPU != settings.DISH_GPU_REQUESTED:
                    gpu_event(  # the substitution is traced, never silent
                        "gpu_fallback",
                        requested=settings.DISH_GPU_REQUESTED,
                        actual=platforms["sana"],
                        reason=f"{settings.DISH_GPU_REQUESTED} spot unavailable (capacity)",
                    )
                return "The dish endpoint is ready"

        # Preempted or failed: bill the time it ran, then start a fresh one.
        gpu_event(
            "preempted_or_failed",
            requested=settings.DISH_GPU,
            actual=state,
            reason="the spot Endpoint stopped by itself (platform preemption)",
        )
        record_cost("sana")
        print(
            f"The dish endpoint went {endpoint_state(endpoint.id)} "
            f"(attempt {attempt}/2): starting a fresh one"
        )
        endpoints.pop("sana", None)
    raise RuntimeError("The dish endpoint was preempted twice: spot capacity is gone")


def record_cost(model: str) -> None:
    started = running_since.pop(model, None)
    if started is not None:
        platform = platforms.get(model, "?")
        add_cost(f"{model} endpoint [{platform}]", time.monotonic() - started, ENDPOINT_PRICE)


def stop_dish_endpoint() -> str:
    """
    Stop the GPU endpoint for the dish. Call it as soon as you don't need it.
    start_dish_endpoint starts it again.
    """
    if "sana" not in running_since:
        return "The dish endpoint isn't running"
    endpoints["sana"].stop()
    endpoints["sana"].wait("10m", until="stopped")
    record_cost("sana")
    return "The dish endpoint is stopped"


def stop_endpoints() -> None:
    """Stop every Endpoint this run started that is still running."""
    for model in list(running_since):
        stop_dish_endpoint()


def running_endpoint(model: str) -> ns.Endpoint:
    if model not in running_since:
        raise ModelRetry(
            f"The {model} endpoint isn't running. Call start_dish_endpoint() first."
        )
    return endpoints[model]


def generate_dish(ctx: RunContext[Card]) -> list[str] | str:
    """
    Generate one batch of dish options and return their paths: the record's
    dish prompt — its component canon under the series style — rendered once
    per seed, DISH_OPTIONS times, each seed sent to the server explicitly.
    Then check the batch with review_dish. Start the dish endpoint first.
    Nothing to pass: the prompt is the record's own, and negations go to the
    factory's negative prompt.
    """
    card = ctx.deps
    if card.plan is None:
        return "Stop: the prompts aren't written yet. Call plan_recipe first."
    if card.dish_batches >= card.max_dish_batches:
        return (
            f"Stop: no dish batches left (max {card.max_dish_batches}). Work with "
            "what you have, or tell the user no dish passed."
        )
    endpoint = running_endpoint("sana")
    prompt = card.dish_prompt
    # Two negative layers: the series rules (settings, global) + this dish's
    # confusions (the planner's, per record — never the dish's own ingredients).
    negative_prompt = settings.DISH_NEGATIVE_PROMPT
    if card.plan.negative_prompt.strip():
        negative_prompt += ", " + card.plan.negative_prompt.strip()
    generator = ImageGenerator(
        endpoint.url,
        settings.SANA_MODEL,
        token=endpoint.token,
        size=settings.DISH_SIZE,
        steps=settings.DISH_STEPS,
        guidance=settings.DISH_GUIDANCE,
        negative_prompt=negative_prompt,
        out_dir=card.media_dir,
    )
    batch = card.dish_batches + 1
    paths = []
    for seed in card.next_seeds(settings.DISH_OPTIONS):
        started = time.monotonic()
        path = generator.generate_image_tool(prompt, prefix=f"dish_seed{seed}", seed=seed)
        card.dishes.append(
            Dish(
                path=path, prompt=prompt, seed=seed, batch=batch,
                sha256=file_sha256(path), gen_s=round(time.monotonic() - started, 2),
            )
        )
        paths.append(path)
    return paths


# --- the voice Job ----------------------------------------------------------------

# The scripts injected into a Job: they run inside the worker container (as /job/<name>),
# never here. Files to ship, not modules to import.
JOBS_DIR = Path(__file__).parent / "jobs"


def job_input(path: Path, what: str) -> Path:
    """A file a Job needs, checked before anything is submitted to Nebius:
    a missing or moved file must cost nothing to find out."""
    if not path.is_file():
        raise FileNotFoundError(f"{what} is not at {path}: no Job was submitted")
    return path


def preempted(job) -> bool:
    """Whether the Job ended in ERROR because Nebius took the spot GPU back."""
    details = job.record["status"].get("state_details") or {}
    return job.status == "ERROR" and details.get("code") == "Preempted"


def run_voice_job(text: str, run_id: str, media_dir: Path) -> str:
    """One voice Job: inject the TTS script + request.json into the worker image,
    wait, copy the WAV and its metrics back, record the cost. Returns the WAV path.

    The voice model comes from settings (cast on 2026-12-11, see
    docs/voice-selection.md): chatterbox cloned from the committed synthetic
    reference (the production take is the trimmed twin), or the Kokoro fallback."""
    name = f"voice-{datetime.now():%Y%m%d-%H%M%S}"
    remote = f"cuoco/runs/{run_id}/voice/{name}"
    local = media_dir / f"{name}.wav"
    media_dir.mkdir(parents=True, exist_ok=True)

    if settings.VOICE_MODEL == "chatterbox":
        script = job_input(JOBS_DIR / "openweights_tts.py", "the TTS script")
        script_name = "openweights_tts.py"
        # inject_files caps at 64 KiB per file: the reference (204 KB) travels
        # in the bucket instead, which the Job has mounted at /data
        ref_remote = f"cuoco/voice/references/{settings.VOICE_REFERENCE.name}"
        reference = job_input(settings.VOICE_REFERENCE, "the voice reference")
        s3("cp", str(reference), f"s3://{settings.BUCKET}/{ref_remote}")
        request = json.dumps(
            {
                "model": "chatterbox",
                "text": text,
                "reference": f"/data/{ref_remote}",
                "exaggeration": settings.VOICE_EXAGGERATION,
                "trim": True,
                "out": f"/data/{remote}",
            }
        )
        inject_files = [
            f"{script.resolve()}:/job/{script_name}",
        ]
        output = "voice-0-trim.wav"  # the production take
    else:  # the Kokoro fallback
        script = job_input(JOBS_DIR / "job_gen.py", "the worker script")
        script_name = "job_gen.py"
        request = json.dumps(
            {
                "kind": "speech",
                "text": text,
                "lang_code": settings.KOKORO_LANG_CODE,
                "voice": settings.KOKORO_VOICE,
                "out": f"/data/{remote}",
            }
        )
        inject_files = [
            f"{script.resolve()}:/job/{script_name}",
        ]
        output = "voice-0.wav"

    local_request = media_dir / f"{name}-request.json"
    local_request.write_text(request)

    started = time.monotonic()
    hf_env = {"HF_TOKEN": settings.HF_TOKEN} if settings.HF_TOKEN else {}
    for attempt in (1, 2):  # a second Job only if Nebius took the GPU back
        job = ns.Job(
            name=f"{name}-{attempt}",
            image=settings.WORKER_IMAGE,
            command=["python", f"/job/{script_name}", "/job/request.json"],
            gpu="h100",
            pricing="spot",
            timeout="1h",  # if anything hangs, the Job stops anyway
            disk="500Gi",
            volumes=[f"s3://{settings.BUCKET}:/data"],
            env=hf_env,
            inject_files=[
                *inject_files,
                f"{local_request.resolve()}:/job/request.json",
            ],
        ).create()
        jobs.append(job)
        job.wait()  # asks Nebius for the Job's state until it ends
        if not preempted(job):
            break
        print(f"Job {job.id} was preempted: creating it once more")
    seconds = time.monotonic() - started
    if job.status != "COMPLETED":
        raise RuntimeError(f"Job {job.id} ended {job.status}: see nebius ai job logs {job.id}")

    s3("cp", f"s3://{settings.BUCKET}/{remote}/{output}", str(local))
    local_metrics = media_dir / f"{name}-metrics.json"
    s3("cp", f"s3://{settings.BUCKET}/{remote}/metrics.json", str(local_metrics))
    metrics = json.loads(local_metrics.read_text())
    gen_s = sum(metrics.get("latency_s", [])) or metrics.get("seconds", 0)
    add_cost(
        f"voice job {job.id[-6:]} [{gpu_platform('job', job.id)}]",
        seconds,
        JOB_PRICE,
        gen_s=gen_s,
    )
    return str(local)


def generate_voice(ctx: RunContext[Card]) -> str:
    """
    Voice the record's own line, in Italian, with the cast voice (chatterbox
    cloned from the committed synthetic reference), as one spot Job, and
    return the WAV path. Nothing to pass: the line is the record's
    `voice_line`, verbatim.
    The gate lets it through only after a dish got PASS.
    """
    card = ctx.deps
    refusal = gate_speech(card)
    if refusal:
        return refusal  # a Stop, not a ModelRetry: retrying can't make a dish pass
    path = run_voice_job(card.record["voice_line"], card.run_id, card.media_dir)
    card.voice = path
    return path
