"""REAL published data: what gem-check can and cannot say about it.

Runs the checks on the two records in data/real/ (sweeps printed in Quantum
Village's own published notebooks) and compares the dips with the dip steps
read from Quantum Village's published light off plot. Writes
examples/real_capture_report.txt and, if matplotlib is installed,
examples/real_sweeps.png.
"""
import json
from pathlib import Path

from gem_check import record
from gem_check.diagnose import diagnose
from gem_check.fit import fit_sweeps

root = Path(__file__).resolve().parents[1]
ref = json.loads((root / "data/reference/qv-17d522b-light-off-plot-dips.json").read_text())
lines = ["REAL DATA published by Quantum Village. Frequency axis UNKNOWN. Not captured by me.", ""]
recs = {}
for name in ("qv-46609ac-pcb-notebook.json", "qv-676e291-checkpoint-notebook.json"):
    rec = record.load(root / "data/real" / name)
    recs[name] = rec
    fit = fit_sweeps(rec["sweeps"], rec["frequency_mhz"])
    d = diagnose(rec["sweeps"], baseline_steps=ref["dip_steps"])
    lines += [f"== {name}  (commit {rec['source']['commit'][:7]}, {rec['n_sweeps']} sweeps)",
              f"fit: {fit['status']}: {'; '.join(fit['reasons'])}",
              "checks: " + json.dumps({k: d[k] for k in ('median_level_mv', 'sweep_level_range_mv', 'read_noise_mv')}),
              "dips (step, depth mV, also in light off plot): " +
              (", ".join(f"({f['step']}, {f['depth_mv']}, {f['in_light_off_baseline']})" for f in d["features"]) or "none"),
              "flags: " + ("; ".join(d["flags"]) or "none"), ""]
lines.append(f"Light off plot dips (read from image, about +/- {ref['error_steps_about']} step): {ref['dip_steps']}")
out = "\n".join(lines) + "\n"
(root / "examples/real_capture_report.txt").write_text(out)
print(out)

try:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, axes = plt.subplots(1, 2, figsize=(11, 3.8))
    for ax, (name, rec) in zip(axes, recs.items()):
        for s in rec["sweeps"]:
            ax.plot(s, lw=0.6, alpha=0.7)
        for st in ref["dip_steps"]:
            ax.axvline(st, color="k", ls=":", lw=0.8)
        ax.set_title(f"REAL, Quantum Village notebook {rec['source']['commit'][:7]}", fontsize=9)
        ax.set_xlabel("sweep step (frequency UNKNOWN)")
        ax.set_ylabel("mV")
    fig.suptitle("Dotted lines: dip steps in Quantum Village's published light off plot", fontsize=9)
    fig.tight_layout()
    fig.savefig(root / "examples/real_sweeps.png", dpi=110)
except ImportError:
    pass
