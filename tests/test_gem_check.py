import json
from pathlib import Path

import pytest

from gem_check import firmware, record, serial_log
from gem_check.fit import fit_sweeps
from gem_check.simulate import simulate_sweeps

FIXTURE = Path(__file__).parent / "fixtures" / "sweep_array_excerpt.h"
F4 = [2614 + 4 * i for i in range(128)]


def test_decoded_tables_match_their_comments():
    # Real firmware tables from Uncut Gem. Each comment states start and step.
    tables = firmware.decode_tables(FIXTURE.read_text())
    t4 = tables["sweepArr4"]  # comment: "2614 start, 4MHz steps"
    off = [i for i, v in enumerate(t4) if abs(v - F4[i]) > 1e-6]
    # Two entries in the published table do not follow the comment:
    # step 99 encodes 3002 MHz (3010 expected) and step 104 repeats step 103 (3026 MHz, 3030 expected).
    assert off == [99, 104]
    assert t4[99] == pytest.approx(3002.0) and t4[104] == pytest.approx(3026.0)
    active = firmware.active_table(FIXTURE.read_text())
    assert active[0] == pytest.approx(2854.0)
    assert active[1] - active[0] == pytest.approx(0.25)
    assert active[-1] == pytest.approx(2885.75)


def test_serial_parser_keeps_complete_sweeps_only():
    good = ["LOOP"] + [str(1500 + i) for i in range(128)]
    lines = ["Let's cook..."] + good + ["LOOP", "1500", "1501"] + good + ["LOOP", "15x0"]
    sweeps, rep = serial_log.parse_serial(lines)
    assert len(sweeps) == 2 and sweeps[0][0] == 1500 and sweeps[0][-1] == 1627
    assert rep == {"complete": 2, "dropped_incomplete": 1, "dropped_bad_line": 1, "other_lines": 1}


def test_record_marks_unknowns_and_checks_integrity(tmp_path):
    sweeps, _ = simulate_sweeps(F4, n_sweeps=6)
    rec = record.make_record(sweeps, F4, simulated=True, board_revision="V2")
    assert rec["simulated"] is True
    assert rec["build"]["diamond_source"] == record.UNKNOWN
    p = tmp_path / "c.json"
    record.save(rec, p)
    assert record.load(p)["n_sweeps"] == 6
    data = json.loads(p.read_text()); data["sweeps"][0][0] += 1; p.write_text(json.dumps(data))
    with pytest.raises(ValueError):
        record.load(p)


@pytest.mark.parametrize("b_mt", [1.0, 2.0, 3.0])
def test_fit_recovers_simulated_field_within_uncertainty(b_mt):
    sweeps, truth = simulate_sweeps(F4, b_parallel_mt=b_mt, strain_e_mhz=3.0, seed=1)
    res = fit_sweeps(sweeps, F4, zero_field_splitting_mhz=6.0, diamond_form="single_crystal")
    assert res["status"] == "ok"
    b, err = res["b_parallel_mt"]
    assert abs(b - b_mt) < 4 * err + 0.01


def test_fit_on_active_fine_table():
    freqs = firmware.active_table(FIXTURE.read_text())
    sweeps, _ = simulate_sweeps(freqs, b_parallel_mt=0.3, seed=2)
    res = fit_sweeps(sweeps, freqs, zero_field_splitting_mhz=6.0, diamond_form="single_crystal")
    assert res["status"] == "ok"
    assert res["b_parallel_mt"][0] == pytest.approx(0.3, abs=0.01)


def test_ok_result_states_axis_and_settings_assumptions():
    sweeps, _ = simulate_sweeps(F4, b_parallel_mt=2.0, strain_e_mhz=3.0, seed=1)
    res = fit_sweeps(sweeps, F4, zero_field_splitting_mhz=6.0, diamond_form="single_crystal")
    assert res["status"] == "ok"
    text = " ".join(res["assumptions"])
    assert "field projection along an assumed NV axis" in text
    assert "same light and microwave settings" in text and "not zero field" in text
    rec = record.make_record(sweeps, F4, simulated=True, microwave_setting="ADF4351 +5 dBm", diamond_form="single_crystal")
    assert rec["schema_version"] == "0.4-draft"
    assert rec["build"]["microwave_setting"] == "ADF4351 +5 dBm"


@pytest.mark.parametrize("form", ["UNKNOWN", "microdiamond_powder"])
def test_no_field_projection_unless_single_crystal(form):
    sweeps, _ = simulate_sweeps(F4, b_parallel_mt=2.0, strain_e_mhz=3.0, seed=1)
    res = fit_sweeps(sweeps, F4, zero_field_splitting_mhz=6.0, diamond_form=form)
    assert res["status"] == "limited" and "b_parallel_mt" not in res
    assert "single crystal" in res["reasons"][0]
    assert res["splitting_mhz"][0] > 100


def test_refuses_without_frequency_axis():
    sweeps, _ = simulate_sweeps(F4, n_sweeps=10)
    assert fit_sweeps(sweeps, record.UNKNOWN)["status"] == "refused"


def test_refuses_when_dip_is_buried_in_noise():
    sweeps, _ = simulate_sweeps(F4, contrast=0.0005, noise_mv=20, n_sweeps=10)
    res = fit_sweeps(sweeps, F4)
    assert res["status"] == "refused"


def test_refuses_with_too_few_sweeps():
    sweeps, _ = simulate_sweeps(F4, n_sweeps=3)
    assert fit_sweeps(sweeps, F4)["status"] == "refused"


def test_zero_field_gives_no_field_value():
    sweeps, _ = simulate_sweeps(F4, b_parallel_mt=0.0, seed=3)
    res = fit_sweeps(sweeps, F4, zero_field_splitting_mhz=6.0, diamond_form="single_crystal")
    assert res["status"] in ("limited", "refused")
    assert "b_parallel_mt" not in res


def test_dip_outside_window_is_refused():
    freqs = firmware.active_table(FIXTURE.read_text())  # 2854 to 2885.75 MHz
    sweeps, _ = simulate_sweeps(freqs, b_parallel_mt=0.55, seed=4)  # dips near the edges
    res = fit_sweeps(sweeps, freqs, zero_field_splitting_mhz=6.0, diamond_form="single_crystal")
    assert res["status"] != "ok"


def test_odd_steps_are_noted_and_bad_decodes_are_not_used():
    text = FIXTURE.read_text()
    tables = firmware.decode_tables(text)
    assert any("sweepArr4" in n and "[99]" in n and "[104]" in n for n in tables["_notes"])
    # Build a broken copy of sweepArr4 whose rows are shuffled, so the decode drops many times
    start = text.index("sweepArr4")
    head, body = text[:start], text[start:]
    lines = body.splitlines()
    rows = [i for i, l in enumerate(lines) if l.strip().startswith("{{")][:128]
    swapped = list(lines)
    for a, b in zip(rows[0:40:2], rows[1:40:2]):
        swapped[a], swapped[b] = lines[b], lines[a]
    broken = head + "\n".join(swapped).replace("sweepArr4", "sweepArrBroken", 1)
    t2 = firmware.decode_tables(broken)
    assert "sweepArrBroken" not in t2
    assert any(s.startswith("sweepArrBroken") for s in t2["_skipped"])


def test_field_needs_the_no_magnet_splitting():
    sweeps, _ = simulate_sweeps(F4, b_parallel_mt=2.0, seed=5)
    res = fit_sweeps(sweeps, F4)
    assert res["status"] == "limited" and "no magnet" in res["reasons"][0]
    assert "b_parallel_mt" not in res


def test_splitting_close_to_the_no_magnet_floor_is_not_a_field():
    sweeps, _ = simulate_sweeps(F4, b_parallel_mt=2.0, seed=5)
    split = fit_sweeps(sweeps, F4)["splitting_mhz"][0]
    res = fit_sweeps(sweeps, F4, zero_field_splitting_mhz=split - 0.01, diamond_form="single_crystal")
    assert res["status"] == "limited" and "apart from zero" in res["reasons"][0]


def test_full_published_table_file():
    """The whole published sweep_array.h, not an excerpt."""
    full = Path(__file__).parent / "fixtures" / "sweep_array_fdc0fcb.h"
    t = firmware.decode_tables(full.read_text())
    assert t["sweepArr"][0] == 2854 and t["sweepArr"][-1] == 2885.75
    skipped = {s.split(":")[0]: s for s in t["_skipped"]}
    assert "[13, 46, 80, 113]" in skipped["sweepArr2"]
    assert "[12, 46, 79, 113]" in skipped["sweepArr1"]
    assert "sweepArr2" not in t and "sweepArr1" not in t


def test_reproduce_claims_script_passes():
    import subprocess
    import sys
    root = Path(__file__).resolve().parents[1]
    r = subprocess.run([sys.executable, str(root / "scripts" / "reproduce_claims.py")], capture_output=True, text=True)
    assert r.returncode == 0, r.stdout
    assert "11 of 11 claims reproduced" in r.stdout


def test_privacy_warnings_before_sharing():
    rec = record.make_record([[1000] * 128], notes="ran at 43.6532, -79.3832, mail me at a.b@example.com",
                             builder="gemfan", firmware_commit="/home/alice/UncutGem")
    w = record.privacy_warnings(rec)
    assert any("email" in x for x in w) and any("coordinates" in x for x in w)
    assert any("build.firmware_commit" in x for x in w)
    clean = record.make_record([[1000] * 128], notes="light off run", builder="gemfan")
    assert record.privacy_warnings(clean) == []


def test_no_magnet_splitting_uncertainty_widens_the_error_and_the_floor():
    sweeps, _ = simulate_sweeps(F4, b_parallel_mt=2.0, seed=5)
    a = fit_sweeps(sweeps, F4, zero_field_splitting_mhz=6.0, diamond_form="single_crystal")
    b = fit_sweeps(sweeps, F4, zero_field_splitting_mhz=6.0, zero_field_splitting_err_mhz=3.0, diamond_form="single_crystal")
    assert a["status"] == b["status"] == "ok"
    assert b["b_parallel_mt"][1] > a["b_parallel_mt"][1]
    assert abs(a["b_parallel_mt"][0] - b["b_parallel_mt"][0]) < 1e-9
    split = (a["b_parallel_mt"][0] * 2 * 28.025) ** 2 + 36.0
    near = fit_sweeps(sweeps, F4, zero_field_splitting_mhz=split ** 0.5 - 1.0, zero_field_splitting_err_mhz=5.0, diamond_form="single_crystal")
    assert near["status"] == "limited" and "combined uncertainty" in near["reasons"][0]


def _coil_data(z0=6.0, b0=0.04, k=0.02, err=0.15, seed=3):
    import numpy as np
    from gem_check import GAMMA_MHZ_PER_MT
    rng = np.random.default_rng(seed)
    cur = np.arange(-100, 101, 25.0)
    split = np.sqrt(z0**2 + (2 * GAMMA_MHZ_PER_MT * (b0 + k * cur))**2) + rng.normal(0, err, cur.size)
    return cur, split, np.full(cur.size, err)


def test_coil_series_recovers_ambient_offset_and_slope():
    from gem_check.coil import fit_coil_series
    cur, split, err = _coil_data()
    res = fit_coil_series(cur, split, err, min_field_mt=0.2)
    assert res["status"] == "ok"
    k, ke = res["coil_projection_mt_per_ma"]
    assert abs(k - 0.02) < 4 * ke
    assert res["runs_below_minimum_field"] >= 1
    assert fit_coil_series(cur, split, err)["status"] == "refused"


def test_coil_held_out_runs_are_predicted_not_fitted():
    from gem_check.coil import fit_coil_series
    cur, split, err = _coil_data(seed=1)
    res = fit_coil_series(cur, split, err, min_field_mt=0.2, held_out_currents=[-50, 75])
    assert res["status"] == "ok" and res["runs_used"] == 6
    assert res["held_out"]["currents_ma"] == [-50.0, 75.0] and res["held_out"]["passed"]
    bad = split.copy(); bad[cur == 50] += 2.0  # a held out run the model cannot explain
    assert fit_coil_series(cur, bad, err, min_field_mt=0.2, held_out_currents=[50])["held_out"]["passed"] is False


def test_fit_limits_projection_below_preset_minimum_field():
    sweeps, _ = simulate_sweeps(F4, b_parallel_mt=2.0, strain_e_mhz=3.0, seed=1)
    ok = fit_sweeps(sweeps, F4, zero_field_splitting_mhz=6.0, diamond_form="single_crystal", min_field_mt=0.5)
    assert ok["status"] == "ok" and any("preset minimum field" in a for a in ok["assumptions"])
    low = fit_sweeps(sweeps, F4, zero_field_splitting_mhz=6.0, diamond_form="single_crystal", min_field_mt=5.0)
    assert low["status"] == "limited" and "minimum field" in low["reasons"][0]


def test_coil_held_out_z_scores_are_calibrated():
    import numpy as np
    from gem_check.coil import fit_coil_series
    zs = []
    for sd in range(60):
        cur, split, err = _coil_data(seed=100 + sd)
        zs += fit_coil_series(cur, split, err, min_field_mt=0.2, held_out_currents=[-75, 50])["held_out"]["z_scores"]
    assert 0.75 < np.std(zs) < 1.25 and abs(np.mean(zs)) < 0.3


def test_every_result_has_a_separate_outcome_and_estimates_carry_an_error_budget():
    good, _ = simulate_sweeps(F4, b_parallel_mt=2.0, strain_e_mhz=3.0, seed=1)
    noisy, _ = simulate_sweeps(F4, b_parallel_mt=2.0, noise_mv=400.0, n_sweeps=6, seed=1)
    cases = {
        "missing_input": [fit_sweeps(good[:3], F4), fit_sweeps(good, record.UNKNOWN), fit_sweeps(good, F4),
                          fit_sweeps(good, F4, zero_field_splitting_mhz=6.0)],
        "acquisition_failure": [fit_sweeps(noisy, F4, zero_field_splitting_mhz=6.0, diamond_form="single_crystal")],
        "inconclusive": [fit_sweeps(good, F4, zero_field_splitting_mhz=6.0, diamond_form="single_crystal", min_field_mt=5.0)],
        "estimate": [fit_sweeps(good, F4, zero_field_splitting_mhz=6.0, diamond_form="single_crystal")],
    }
    for outcome, results in cases.items():
        assert [r["outcome"] for r in results] == [outcome] * len(results), outcome
    est = cases["estimate"][0]
    budget = est["error_budget"]
    assert budget["fit_precision_mt"] == est["b_parallel_mt"][1]
    assert abs(budget["splitting_step_mt"] - 4.0 / (2 * 28.025)) < 1e-3
    assert abs(budget["one_dip_step_mt"] - 4.0 / 28.025) < 1e-3
    assert all("not included" in budget[k] for k in ("frequency_axis", "calibration", "model"))
