"""Unit conversions and inconsistent capture metadata."""
import json

import pytest

from gem_check import GAMMA_MHZ_PER_MT, one_dip_step_mt, record, splitting_step_mt
from gem_check.fit import fit_sweeps
from gem_check.simulate import simulate_sweeps

F4 = [2614 + 4 * i for i in range(128)]


def test_step_conversions_are_defined_and_are_not_an_accuracy_floor():
    # One 4 MHz step in the splitting is about 0.07 mT (delta f / 2 gamma).
    assert splitting_step_mt(4.0) == pytest.approx(4.0 / (2 * GAMMA_MHZ_PER_MT))
    assert splitting_step_mt(4.0) == pytest.approx(0.0714, abs=1e-3)
    # If one dip moves one 4 MHz step, that is about 0.14 mT (delta f / gamma).
    assert one_dip_step_mt(4.0) == pytest.approx(4.0 / GAMMA_MHZ_PER_MT)
    assert one_dip_step_mt(4.0) == pytest.approx(0.1427, abs=1e-3)
    # Fine table: 0.25 MHz steps on the current sweepArr.
    assert splitting_step_mt(0.25) == pytest.approx(0.0045, abs=1e-4)
    assert splitting_step_mt(4.0) == pytest.approx(2 * splitting_step_mt(2.0))


def test_error_budget_reports_both_step_conversions():
    sweeps, _ = simulate_sweeps(F4, b_parallel_mt=2.0, strain_e_mhz=3.0, seed=1)
    est = fit_sweeps(sweeps, F4, zero_field_splitting_mhz=6.0, diamond_form="single_crystal")
    budget = est["error_budget"]
    assert budget["splitting_step_mt"] == pytest.approx(splitting_step_mt(4.0), abs=1e-3)
    assert budget["one_dip_step_mt"] == pytest.approx(one_dip_step_mt(4.0), abs=1e-3)
    assert "sweep_step_mt" not in budget


def test_consistent_record_has_no_metadata_problems():
    sweeps, _ = simulate_sweeps(F4, n_sweeps=6)
    rec = record.make_record(sweeps, F4, simulated=True, diamond_form="single_crystal")
    assert record.metadata_problems(rec) == []


def test_inconsistent_n_sweeps_and_frequency_length_are_flagged():
    sweeps, _ = simulate_sweeps(F4, n_sweeps=6)
    rec = record.make_record(sweeps, F4, simulated=True)
    rec["n_sweeps"] = 5
    rec["frequency_mhz"] = F4[:-3]
    rec["units"]["frequency"] = "GHz"
    problems = record.metadata_problems(rec)
    assert any("n_sweeps" in p for p in problems)
    assert any("frequency axis length" in p for p in problems)
    assert any("not MHz" in p for p in problems)


def test_unrecognised_diamond_form_and_non_numeric_axis_are_flagged():
    sweeps, _ = simulate_sweeps(F4, n_sweeps=4)
    rec = record.make_record(sweeps, F4, simulated=True, diamond_form="single_crystal")
    rec["build"]["diamond_form"] = "cubic"
    rec["frequency_mhz"] = ["2854 MHz"] + F4[1:]
    problems = record.metadata_problems(rec)
    assert any("diamond_form" in p for p in problems)
    assert any("non-numeric" in p for p in problems)


def test_checksum_mismatch_is_flagged_without_loading():
    sweeps, _ = simulate_sweeps(F4, n_sweeps=4)
    rec = record.make_record(sweeps, F4, simulated=True)
    rec["sweeps"][0][0] += 1
    problems = record.metadata_problems(rec)
    assert any("checksum" in p for p in problems)


def test_published_real_records_have_consistent_metadata():
    from pathlib import Path
    root = Path(__file__).resolve().parents[1] / "data" / "real"
    for path in sorted(root.glob("*.json")):
        rec = json.loads(path.read_text())
        assert record.metadata_problems(rec) == [], path
