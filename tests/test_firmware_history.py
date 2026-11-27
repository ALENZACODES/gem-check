"""Decode sweepArr at every Uncut Gem commit that changed sweep_array.h."""
import json
from pathlib import Path

import pytest

from gem_check import firmware

HISTORY = Path(__file__).parent / "fixtures" / "sweeparr_history"
MANIFEST = json.loads((HISTORY / "MANIFEST.json").read_text())
COMMITS = MANIFEST["commits"]

# Decoded values checked from the published files (not from the comments).
USABLE = {
    "8225729": {"start": 2806.0, "end": 2933.0, "step": 1.0},
    "61a6ad7": {"start": 2670.0, "end": 3066.875, "step": 3.125},
    "fe1c918": {"start": 2854.0, "end": 2885.75, "step": 0.25},
    "d5a2e78": {"start": 2854.0, "end": 2885.75, "step": 0.25},
    "898a673": {"start": 2854.0, "end": 2885.75, "step": 0.25},
    "fdc0fcb": {"start": 2854.0, "end": 2885.75, "step": 0.25},
}
# Comments claim a regular grid, but the published table has 127 rows.
UNUSABLE_COMMENTED = {
    "6712c21": "0.125MHz",
    "f02c485": "4MHz",
    "c7868aa": "4MHz",
    "ce2bbb8": "4MHz",
}


@pytest.mark.parametrize("entry", COMMITS, ids=[e["short"] for e in COMMITS])
def test_decode_sweeparr_at_each_table_commit(entry):
    text = (HISTORY / entry["fixture"]).read_text()
    tables = firmware.decode_tables(text)
    short = entry["short"]
    if short in USABLE:
        assert "sweepArr" in tables
        a = tables["sweepArr"]
        expected = USABLE[short]
        steps = {round(b - x, 6) for x, b in zip(a, a[1:])}
        assert len(a) == 128
        assert a[0] == expected["start"] and a[-1] == expected["end"]
        assert steps == {expected["step"]}
    else:
        skipped = [s for s in tables.get("_skipped", []) if s.startswith("sweepArr:")]
        assert "sweepArr" not in tables
        assert any("127 rows instead of 128" in s for s in skipped)
        assert short in UNUSABLE_COMMENTED
        assert UNUSABLE_COMMENTED[short] in entry["comment"]


def test_early_2614_comments_do_not_match_a_usable_decode():
    """f02c485 to ce2bbb8 comment 2614 MHz in 4 MHz steps, but are not an axis."""
    shorts = ["f02c485", "c7868aa", "ce2bbb8"]
    rows = [e for e in COMMITS if e["short"] in shorts]
    assert [e["short"] for e in rows] == shorts
    for e in rows:
        assert "2614" in e["comment"] and "4MHz" in e["comment"]
        tables = firmware.decode_tables((HISTORY / e["fixture"]).read_text())
        assert "sweepArr" not in tables


def test_current_published_file_matches_history_for_fdc0fcb():
    full = Path(__file__).parent / "fixtures" / "sweep_array_fdc0fcb.h"
    a = firmware.decode_tables(full.read_text())["sweepArr"]
    hist = next(e for e in COMMITS if e["short"] == "fdc0fcb")
    b = firmware.decode_tables((HISTORY / hist["fixture"]).read_text())["sweepArr"]
    assert a == b
    assert a[0] == 2854.0 and a[-1] == 2885.75
