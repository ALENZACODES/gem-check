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
    res = fit_sweeps(sweeps, F4, zero_field_splitting_mhz=6.0)
    assert res["status"] == "ok"
    b, err = res["b_parallel_mt"]
    assert abs(b - b_mt) < 4 * err + 0.01


def test_fit_on_active_fine_table():
    freqs = firmware.active_table(FIXTURE.read_text())
    sweeps, _ = simulate_sweeps(freqs, b_parallel_mt=0.3, seed=2)
    res = fit_sweeps(sweeps, freqs, zero_field_splitting_mhz=6.0)
    assert res["status"] == "ok"
    assert res["b_parallel_mt"][0] == pytest.approx(0.3, abs=0.01)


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
    res = fit_sweeps(sweeps, F4, zero_field_splitting_mhz=6.0)
    assert res["status"] in ("limited", "refused")
    assert "b_parallel_mt" not in res


def test_dip_outside_window_is_refused():
    freqs = firmware.active_table(FIXTURE.read_text())  # 2854 to 2885.75 MHz
    sweeps, _ = simulate_sweeps(freqs, b_parallel_mt=0.55, seed=4)  # dips near the edges
    res = fit_sweeps(sweeps, freqs, zero_field_splitting_mhz=6.0)
    assert res["status"] != "ok"
