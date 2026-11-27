"""Same input, two pipelines: Uncut Gem's notebook steps and Gem Check.

Input: the 25 real sweeps Quantum Village published in its PCB notebook
(data/real/qv-46609ac-pcb-notebook.json).

Notebook steps, re-implemented here from Quantum Village's
jupyter/uncut_measure_clean.ipynb at commit 17d522b: average the sweeps and plot
them against MHZ = 2614 + 4 * i. That notebook also subtracts a light off
average taken just before; no light off sweeps were published with these 25,
so that step is skipped and the trace is the plain average. This is my
re-implementation, not a run of their notebook.

Gem Check: fit and checks on the same record. Writes
examples/notebook_comparison.txt.
"""
from pathlib import Path

import numpy as np

from gem_check import firmware, record
from gem_check.diagnose import diagnose
from gem_check.fit import fit_sweeps

root = Path(__file__).resolve().parents[1]
rec = record.load(root / "data/real/qv-46609ac-pcb-notebook.json")
sweeps = np.asarray(rec["sweeps"], float)
mean = sweeps.mean(axis=0)
mhz = [2614 + 4 * i for i in range(128)]
tables = firmware.decode_tables((root / "tests/fixtures/sweep_array_fdc0fcb.h").read_text())
d = diagnose(rec["sweeps"])
steps = [f["step"] for f in d["features"]]
fit = fit_sweeps(rec["sweeps"], rec["frequency_mhz"])

lines = [
    "Same input: 25 real sweeps published by Quantum Village (commit 46609ac). Not captured by me.",
    "",
    "Notebook steps (re-implemented, light off subtraction skipped: none published with these sweeps)",
    f"  axis set in the notebook code: 2614 + 4i MHz; the four dips of the average read on it: "
    + ", ".join(f"{mhz[s]} MHz" for s in steps),
    "  saved with the result: a plot; which table the device ran, control runs and build details are not recorded; no refusal step",
    "",
    "Gem Check on the same record",
    f"  fit: {fit['status']}: {'; '.join(fit['reasons'])}",
    "  dips (step, width in steps): " + ", ".join(f"({f['step']}, {f['width_steps']})" for f in d["features"]),
    "  flags: " + ("; ".join(d["flags"]) or "none"),
    "  the same steps read on sweepArr, the table the published firmware sweeps: "
    + ", ".join(f"{tables['sweepArr'][s]} MHz" for s in steps),
    "",
    "Both see the same four dips. The notebook reads them on the axis set in its code;",
    "Gem Check says the axis is not recorded, shows what each table would imply, and fits nothing.",
]
out = root / "examples/notebook_comparison.txt"
out.write_text("\n".join(lines) + "\n")
print(out.read_text())
