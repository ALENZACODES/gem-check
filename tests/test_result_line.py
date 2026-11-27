"""Short human readable result lines on common fit outcomes."""
from gem_check import record
from gem_check.fit import fit_sweeps, result_line
from gem_check.simulate import simulate_sweeps

F4 = [2614 + 4 * i for i in range(128)]


def test_missing_table_tells_the_next_measurement():
    sweeps, _ = simulate_sweeps(F4, n_sweeps=8)
    res = fit_sweeps(sweeps, record.UNKNOWN)
    line = res["result_line"]
    assert line == result_line(res)
    assert "frequency table is missing" in line
    assert "Next: record which firmware table ran." in line


def test_too_few_sweeps_asks_for_more():
    sweeps, _ = simulate_sweeps(F4, n_sweeps=3)
    line = fit_sweeps(sweeps, F4)["result_line"]
    assert "too few sweeps" in line
    assert "at least five" in line


def test_missing_no_magnet_run_is_named():
    sweeps, _ = simulate_sweeps(F4, b_parallel_mt=2.0, seed=5)
    line = fit_sweeps(sweeps, F4)["result_line"]
    assert "no magnet splitting was not given" in line
    assert "no magnet run" in line


def test_non_single_crystal_mentions_the_method_restriction():
    sweeps, _ = simulate_sweeps(F4, b_parallel_mt=2.0, strain_e_mhz=3.0, seed=1)
    res = fit_sweeps(sweeps, F4, zero_field_splitting_mhz=6.0, diamond_form="microdiamond_powder")
    line = res["result_line"]
    assert "documented single crystal" in line
    assert "splitting" in line.lower()
    assert "Next: record the diamond form." in line


def test_ok_estimate_is_not_called_calibrated_accuracy():
    sweeps, _ = simulate_sweeps(F4, b_parallel_mt=2.0, strain_e_mhz=3.0, seed=1)
    res = fit_sweeps(sweeps, F4, zero_field_splitting_mhz=6.0, diamond_form="single_crystal")
    assert res["status"] == "ok"
    line = res["result_line"]
    assert "estimated field" in line
    assert "not calibrated accuracy" in line
    assert "calibrated reference" in line


def test_published_capture_result_line_matches_the_missing_table_case():
    from pathlib import Path
    rec = record.load(Path(__file__).resolve().parents[1] / "data/real/qv-46609ac-pcb-notebook.json")
    res = fit_sweeps(rec["sweeps"], rec["frequency_mhz"])
    assert "frequency table is missing" in res["result_line"]
