"""The grouped clip requests: one Job per stage, N items, one model load each.

`clip_batch.py` builds its requests with two pure functions — tested here; the
Grouped Jobs themselves ran live on 2026-12-28 (8 items each) and their
`latency.json` is the receipt. The job payloads accept "items" and loop with
one lazy model load; a request without "items" behaves as exactly one item
(the 095 path, unchanged)."""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "scripts"))

from clip_batch import MARGIN_W, PAN_FIRST, PAN_LAST, margin_items, pilot_items  # noqa: E402

RIDS = ["001", "021"]


def test_pilot_items_carry_the_095_pin_and_per_record_paths():
    items = pilot_items(RIDS, "cuoco/runs/clip-batch/group-pilots")
    assert [i["name"] for i in items] == RIDS
    for item in items:
        assert item["seed"] == 7 and item["num_frames"] == 81 and item["fps"] == 16
        assert (item["width"], item["height"]) == (832, 480)
        assert item["steps"] == 20 and item["guidance_scale"] == 1.0
    assert items[0]["image"].endswith("first_frame_001.png")
    assert items[0]["out"].endswith("pilot_001.mp4")
    assert items[1]["image"].endswith("first_frame_021.png")


def test_margin_items_are_nativ_canvas_with_the_095_width():
    items = margin_items(RIDS, "cuoco/runs/clip-batch/group-margins")
    for item in items:
        assert (item["canvas_w"], item["canvas_h"]) == (1024, 512)  # native SDXL canvas
        assert item["margin"] == MARGIN_W == 134
        assert item["first_frame"] == PAN_FIRST == 32 and item["last_frame"] == PAN_LAST == 80
        assert item["steps"] == 25 and item["guidance"] == 5.5
    assert items[0]["out_dir"].endswith("/001") and items[0]["frames_dir"].endswith("frames-001")


def test_every_record_gets_its_own_paths_across_stages():
    pilots = pilot_items(RIDS, "r")
    margins = margin_items(RIDS, "r")
    outs = {p["out"] for p in pilots} | {m["out_dir"] for m in margins}
    assert len(outs) == 2 * len(RIDS)  # no collision between records or stages


def test_the_disclosure_lands_in_the_metadata_contract():
    from clip_batch import AI_DISCLOSURE

    assert AI_DISCLOSURE.startswith("AI-generated media")
