"""SIMULATED example: what a wrong frequency axis does to a field estimate.

The sweeps are simulated as if the device emitted the frequencies actually
encoded in Uncut Gem's 4 MHz table (sweepArr4), which has two entries that
differ from its comment. They are then analysed twice: with the axis the
comment implies (2614 + 4 * i MHz) and with the decoded axis.
No real sensor data is used.
"""
from pathlib import Path

from gem_check import firmware
from gem_check.fit import fit_sweeps
from gem_check.simulate import simulate_sweeps

header = Path(__file__).resolve().parents[1] / "tests" / "fixtures" / "sweep_array_excerpt.h"
decoded = firmware.decode_tables(header.read_text())["sweepArr4"]
assumed = [2614 + 4 * i for i in range(128)]

print("SIMULATED DATA. b_true_mT | assumed axis: b +/- err | decoded axis: b +/- err")
for b in (4.8, 5.0, 5.1):
    sweeps, _ = simulate_sweeps(decoded, b_parallel_mt=b, seed=0)
    a = fit_sweeps(sweeps, assumed, zero_field_splitting_mhz=6.0, diamond_form="single_crystal")["b_parallel_mt"]
    d = fit_sweeps(sweeps, decoded, zero_field_splitting_mhz=6.0, diamond_form="single_crystal")["b_parallel_mt"]
    print(f"{b:9.2f} | {a[0]:.4f} +/- {a[1]:.4f} | {d[0]:.4f} +/- {d[1]:.4f}")
