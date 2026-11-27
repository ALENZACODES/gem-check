"""SIMULATED figure for examples/axis_check.py: fitted field against the true field.

Writes examples/axis_check.png. Needs matplotlib.
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from gem_check import firmware
from gem_check.fit import fit_sweeps
from gem_check.simulate import simulate_sweeps

root = Path(__file__).resolve().parents[1]
decoded = firmware.decode_tables((root / "tests/fixtures/sweep_array_excerpt.h").read_text())["sweepArr4"]
assumed = [2614 + 4 * i for i in range(128)]
bs = np.round(np.arange(4.6, 5.31, 0.05), 3)
rows = []
for b in bs:
    sweeps, _ = simulate_sweeps(decoded, b_parallel_mt=float(b), seed=0)
    ra = fit_sweeps(sweeps, assumed, zero_field_splitting_mhz=6.0, diamond_form="single_crystal")
    rd = fit_sweeps(sweeps, decoded, zero_field_splitting_mhz=6.0, diamond_form="single_crystal")
    if ra["status"] == "refused" or rd["status"] == "refused":
        continue
    rows.append((b, *ra["b_parallel_mt"], *rd["b_parallel_mt"]))
r = np.array(rows)
fig, ax = plt.subplots(figsize=(6.5, 3.8))
ax.errorbar(r[:, 0], r[:, 1] - r[:, 0], yerr=r[:, 2], fmt="o", label="axis from the comment (2614 + 4i MHz)")
ax.errorbar(r[:, 0], r[:, 3] - r[:, 0], yerr=r[:, 4], fmt="s", label="axis decoded from the registers")
ax.axhline(0, color="k", lw=0.7)
ax.set_xlabel("true field along one NV axis, mT (SIMULATED)")
ax.set_ylabel("fitted minus true, mT")
ax.set_title("SIMULATED: sweepArr4 entries 99 and 104 bias the fit", fontsize=10)
ax.legend(fontsize=8)
fig.tight_layout()
fig.savefig(root / "examples/axis_check.png", dpi=110)
print("\n".join(f"{b:.2f}: assumed {a:+.4f}, decoded {d:+.4f}" for b, a, _, d, _ in [(x[0], x[1]-x[0], 0, x[3]-x[0], 0) for x in r]))
