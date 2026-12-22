"""What a run is priced with, and the files it leaves: in plain code.

The spot rate moves every day (factory rule 5), so a live run reads it instead
of assuming it — and says in its trace which one it used. A rendered option is
a file on disk before it is anything else: a resume must tell a whole one from
half of one.
"""

import io
import json
import re
from pathlib import Path

import pytest
from PIL import Image

from pipeline import gpu_tools, gpu_utils
from pipeline.media import file_sha256, png_opens

ITEMS = [  # the shape of api.nebius.cloud/billing/v1alpha1/spot-price
    {"region": "eu-north1", "computeInstance": {"platform": "gpu-h100-sxm"},
     "price": {"value": "2.276", "currency": "usd"}, "effectiveTime": "2026-12-19T10:00:00Z"},
    {"region": "eu-north1", "computeInstance": {"platform": "gpu-h100-sxm"},
     "price": {"value": "1.9", "currency": "usd"}, "effectiveTime": "2026-12-21T08:00:00Z"},
    {"region": "eu-south1", "computeInstance": {"platform": "gpu-h100-sxm"},
     "price": {"value": "1.52", "currency": "usd"}, "effectiveTime": "2026-12-21T09:00:00Z"},
    {"region": "eu-north1", "computeInstance": {"platform": "gpu-l40s-a"},
     "price": {"value": "0.7", "currency": "usd"}, "effectiveTime": "2026-12-21T09:00:00Z"},
]


@pytest.fixture
def spot_endpoint(monkeypatch):
    """Stands in for Nebius's public spot-price endpoint."""

    def serve(payload=None, error=None):
        class Response:
            def __enter__(self):
                return io.StringIO(json.dumps(payload))

            def __exit__(self, *args):
                return False

        def urlopen(url, timeout=None):
            if error is not None:
                raise error
            return Response()

        monkeypatch.setattr("urllib.request.urlopen", urlopen)

    return serve


# --- the spot rate ------------------------------------------------------------------------


def test_the_latest_price_of_the_platform_in_the_region_wins(spot_endpoint):
    spot_endpoint({"items": ITEMS})

    assert gpu_utils.spot_rate() == 1.9
    assert gpu_utils.spot_rate(region="eu-south1") == 1.52


@pytest.mark.parametrize("payload", [{"items": []}, {"items": ITEMS[3:]}, {}, {"items": [{"region": "eu-north1"}]}])
def test_no_price_for_the_platform_is_no_price(spot_endpoint, payload):
    spot_endpoint(payload)

    assert gpu_utils.spot_rate() is None


def test_an_unreadable_endpoint_is_no_price_not_a_crash(spot_endpoint, capsys):
    spot_endpoint(error=OSError("no route"))

    assert gpu_utils.spot_rate() is None
    assert "spot price not read" in capsys.readouterr().out


def test_a_live_run_is_priced_with_todays_rate(spot_endpoint, capsys):
    pinned = gpu_tools.ENDPOINT_PRICE
    spot_endpoint({"items": ITEMS})

    prices = gpu_tools.refresh_prices()

    assert prices["source"] == "live" and prices["usd_per_hour"] == 1.9
    assert gpu_tools.ENDPOINT_PRICE == gpu_tools.JOB_PRICE == 1.9 != pinned
    gpu_utils.add_cost("an endpoint", 3600, gpu_tools.ENDPOINT_PRICE)
    assert gpu_utils.costs[-1]["usd"] == 1.9  # a GPU hour, at the live rate
    assert "1.9 USD/h (live)" in capsys.readouterr().out


def test_when_the_rate_cant_be_read_the_pins_stand_and_the_trace_says_so(spot_endpoint):
    pinned = gpu_tools.ENDPOINT_PRICE
    spot_endpoint(error=OSError("no route"))

    prices = gpu_tools.refresh_prices()

    assert gpu_tools.ENDPOINT_PRICE == pinned and prices["source"] == "pinned"
    assert prices["usd_per_hour"] == pinned


# --- the files a run leaves ----------------------------------------------------------------


def a_png(path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    Image.new("RGB", (8, 8), "white").save(path)
    return path


def test_a_whole_png_opens_and_half_a_one_does_not(tmp_path):
    whole = a_png(tmp_path / "whole.png")
    data = whole.read_bytes()
    half = tmp_path / "half.png"
    half.write_bytes(data[: len(data) // 2])  # what a killed process leaves behind
    junk = tmp_path / "junk.png"
    junk.write_bytes(b"not a png")

    assert png_opens(whole) is True
    assert png_opens(half) is False
    assert png_opens(junk) is False
    assert png_opens(tmp_path / "never_written.png") is False


def test_the_fingerprint_is_the_files_content(tmp_path):
    first, same, other = a_png(tmp_path / "a.png"), a_png(tmp_path / "b.png"), a_png(tmp_path / "c.png")
    Image.new("RGB", (8, 8), "black").save(other)

    assert re.fullmatch(r"[0-9a-f]{64}", file_sha256(first))
    assert file_sha256(first) == file_sha256(same) != file_sha256(other)
