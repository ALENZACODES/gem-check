"""Tests on REAL sweeps published by Quantum Village (see data/real/)."""
import json
from pathlib import Path

import numpy as np

from gem_check import record
from gem_check.diagnose import diagnose
from gem_check.fit import fit_sweeps
from gem_check.simulate import simulate_sweeps

ROOT = Path(__file__).resolve().parents[1]
PCB = ROOT / "data/real/qv-46609ac-pcb-notebook.json"
CKPT = ROOT / "data/real/qv-676e291-checkpoint-notebook.json"
REF = json.loads((ROOT / "data/reference/qv-17d522b-light-off-plot-dips.json").read_text())


def test_real_records_load_with_checksum_and_source():
    for p, n in ((PCB, 25), (CKPT, 15)):
        rec = record.load(p)
        assert rec["simulated"] is False
        assert rec["frequency_mhz"] == record.UNKNOWN
        assert rec["n_sweeps"] == n and all(len(s) == 128 for s in rec["sweeps"])
        assert rec["source"]["commit"] in rec["source"]["url"]
        assert "AGPL-3.0" in rec["build"]["licence"]


def test_fit_refuses_real_data_without_axis():
    res = fit_sweeps(record.load(PCB)["sweeps"], record.UNKNOWN)
    assert res["status"] == "refused" and "UNKNOWN" in res["reasons"][0]


def test_real_dips_line_up_with_published_light_off_plot():
    d = diagnose(record.load(PCB)["sweeps"], baseline_steps=REF["dip_steps"])
    assert [f["step"] for f in d["features"]] == [19, 52, 86, 118]
    assert all(f["in_light_off_baseline"] for f in d["features"])
    assert any("light off" in fl for fl in d["flags"])


def test_drift_flag_on_checkpoint_notebook():
    d = diagnose(record.load(CKPT)["sweeps"])
    assert d["features"] == []
    assert any("drift" in fl for fl in d["flags"])


def test_simulated_resonance_not_matched_to_unrelated_baseline():
    freqs = [2854 + 0.25 * i for i in range(128)]
    sweeps, _ = simulate_sweeps(freqs, b_parallel_mt=0.2, strain_e_mhz=1.0, fwhm_mhz=1.0, contrast=0.02, seed=1)
    d = diagnose(sweeps, baseline_steps=[0, 127])
    assert d["features"] and not any(f["in_light_off_baseline"] for f in d["features"])


def test_browser_copies_match_the_records():
    for name in ("qv-46609ac-pcb-notebook.json", "qv-676e291-checkpoint-notebook.json"):
        assert (ROOT / "docs/data" / name).read_bytes() == (ROOT / "data/real" / name).read_bytes()



def test_four_dips_open_question():
    """The open question in docs/PHYSICS-ASSUMPTIONS.md. Records the evidence; decides nothing."""
    from gem_check import firmware
    tables = firmware.decode_tables((ROOT / "tests/fixtures/sweep_array_fdc0fcb.h").read_text())
    feats = diagnose(record.load(PCB)["sweeps"])["features"]
    dips = [f["step"] for f in feats]
    assert dips == [19, 52, 86, 118]
    # Spacing alone cannot show an artefact: a single crystal with the field along one NV axis gives
    # four lines at D +/- gB and D +/- gB/3, evenly spaced, outer to inner splitting ratio 3.
    f = [tables["sweepArr"][s] for s in dips]
    assert f == [2858.75, 2867.0, 2875.5, 2883.5]
    ratio = (f[3] - f[0]) / (f[2] - f[1])
    assert 2.8 < ratio < 3.0 and abs(sum(f) / 4 - 2871.2) < 0.2
    # Width: each dip is 1 or 2 steps. On sweepArr (0.25 MHz steps) that is at most 0.5 MHz, narrower
    # than the about 2 MHz nitrogen 14 hyperfine spacing inside an NV line. On sweepArr4 (4 MHz steps)
    # it would be 4 to 8 MHz, a plausible NV linewidth. So width points to an artefact only on sweepArr.
    widths = [x["width_steps"] for x in feats]
    assert max(widths) <= 2
    assert max(widths) * 0.25 < 2.0 and min(widths) * 4.0 >= 4.0


def test_worked_example_page_is_reproduced_by_its_script():
    import os
    import subprocess
    import sys
    page = ROOT / "docs/WORKED-EXAMPLE.md"
    before = page.read_text()
    env = {**os.environ, "PYTHONPATH": str(ROOT)}
    subprocess.run([sys.executable, str(ROOT / "examples/worked_example.py")], check=True, env=env,
                   capture_output=True)
    assert page.read_text() == before
    assert "outcome: `missing_input`" in before and "about 0.44 mT" in before and "about 7.07 mT" in before
