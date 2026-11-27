"""Reproduce every number Gem Check's public write ups rely on.

Run from the repository root:  python scripts/reproduce_claims.py
Each claim prints PASS or FAIL with the value it measured. Exit code 1 if any
claim fails. Uses only files in this repository: the published firmware table
file (tests/fixtures/sweep_array_fdc0fcb.h, Quantum Village, AGPL-3.0), the historical
sweepArr excerpts in tests/fixtures/sweeparr_history/, the two
real records in data/real/ and the light off plot dips in data/reference/.
Field values here come from SIMULATED sweeps only.
"""
import json
import sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(root))

from gem_check import firmware, record  # noqa: E402
from gem_check.diagnose import diagnose  # noqa: E402
from gem_check.fit import fit_sweeps  # noqa: E402
from gem_check.simulate import simulate_sweeps  # noqa: E402

results = []


def claim(text, ok, measured):
    results.append(ok)
    print(f"{'PASS' if ok else 'FAIL'}  {text}\n      measured: {measured}")


tables = firmware.decode_tables((root / "tests/fixtures/sweep_array_fdc0fcb.h").read_text())

a = tables["sweepArr"]
steps = {round(b - x, 4) for x, b in zip(a, a[1:])}
claim("Default table sweepArr runs 2854 to 2885.75 MHz in 0.25 MHz steps",
      len(a) == 128 and a[0] == 2854 and a[-1] == 2885.75 and steps == {0.25},
      f"{len(a)} steps, {a[0]} to {a[-1]} MHz, step sizes {sorted(steps)}")

import re  # noqa: E402
cpp = (root / "tests/fixtures/adf4350_fdc0fcb.cpp").read_text()
used = sorted(set(re.findall(r"\b(sweepArr\w*)\[", cpp)))
claim("The firmware's sweep code (adf4350.cpp) reads only the table named sweepArr",
      used == ["sweepArr"], f"tables indexed in adf4350.cpp: {used}")

half = min(a[-1] - 2870.0, 2870.0 - a[0])  # room on the tighter side of 2870 MHz
b_max0 = (a[-1] - 2870.0) / 28.0
b_max20 = ((a[-1] - 2870.0) ** 2 - 10.0 ** 2) ** 0.5 / 28.0  # 20 MHz no magnet splitting, so 10 MHz each side
claim("sweepArr has a calculated limit (dip centre on the last step, D = 2870 MHz) of about 0.56 mT along an NV axis, or about 0.43 mT if the no magnet splitting is 20 MHz; not a demonstrated range",
      0.55 <= b_max0 <= 0.57 and 0.42 <= b_max20 <= 0.44 and half >= a[-1] - 2870.0,
      f"upper dip limit {a[-1]} MHz -> {b_max0:.3f} mT; with 20 MHz splitting {b_max20:.3f} mT")

a4 = tables["sweepArr4"]
off = {i: a4[i] for i in range(128) if abs(a4[i] - (2614 + 4 * i)) > 1e-6}
claim("sweepArr4 matches 2614 + 4i MHz except step 99 (3002, not 3010) and step 104 (3026, not 3030)",
      off == {99: 3002.0, 104: 3026.0}, f"steps differing from the comment: {off}")

sk = {s.split(":")[0]: s for s in tables.get("_skipped", [])}
claim("sweepArr2 and sweepArr1 decode with drops at four steps each, so they are not used as an axis",
      "[13, 46, 80, 113]" in sk.get("sweepArr2", "") and "[12, 46, 79, 113]" in sk.get("sweepArr1", ""),
      f"sweepArr2: {sk.get('sweepArr2', 'not skipped')} | sweepArr1: {sk.get('sweepArr1', 'not skipped')}")

assumed = [2614 + 4 * i for i in range(128)]
worst, at = 0.0, None
for i in range(15):
    b = round(4.6 + 0.05 * i, 3)  # same grid as examples/axis_figure.py
    sw, _ = simulate_sweeps(a4, b_parallel_mt=b, seed=0)
    fa = fit_sweeps(sw, assumed, zero_field_splitting_mhz=6.0, diamond_form="single_crystal")
    if "b_parallel_mt" in fa and abs(fa["b_parallel_mt"][0] - b) > worst:
        worst, at = abs(fa["b_parallel_mt"][0] - b), b
claim("SIMULATED: the commented axis shifts the field estimate by up to about 0.05 mT near those steps",
      0.04 <= worst <= 0.055, f"largest error {worst:.4f} mT at a true {at} mT (simulated, 4.6 to 5.3 mT)")

ref = json.loads((root / "data/reference/qv-17d522b-light-off-plot-dips.json").read_text())
r1 = record.load(root / "data/real/qv-46609ac-pcb-notebook.json")
r2 = record.load(root / "data/real/qv-676e291-checkpoint-notebook.json")
f1, f2 = fit_sweeps(r1["sweeps"], r1["frequency_mhz"]), fit_sweeps(r2["sweeps"], r2["frequency_mhz"])
claim("40 real published sweeps (25 + 15): field fit refused on both, no axis saved",
      r1["n_sweeps"] + r2["n_sweeps"] == 40 and f1["status"] == f2["status"] == "refused",
      f"{r1['n_sweeps']} + {r2['n_sweeps']} sweeps; {f1['status']}: {f1['reasons'][0]}")

d1 = diagnose(r1["sweeps"], baseline_steps=ref["dip_steps"])
dips = [f["step"] for f in d1["features"]]
near = all(min(abs(s - t) for t in ref["dip_steps"]) <= 2 for s in dips)
claim("In the 25, four dips sit within two steps of the dips in the plot titled 'led OFF no magnet'",
      len(dips) == 4 and near, f"dips at {dips}; plot dips {ref['dip_steps']} (read from the image)")

d2 = diagnose(r2["sweeps"])
claim("The 15 drift about 212 mV against about 8 mV read noise",
      200 <= d2["sweep_level_range_mv"] <= 220 and 7 <= d2["read_noise_mv"] <= 10,
      f"level range {d2['sweep_level_range_mv']} mV, read noise {d2['read_noise_mv']} mV")

sw, _ = simulate_sweeps(a4, b_parallel_mt=2.0, seed=5)
fz = fit_sweeps(sw, a4)
claim("SIMULATED: no field is reported without the splitting measured with no magnet",
      fz["status"] == "limited" and "b_parallel_mt" not in fz, f"{fz['status']}: {fz['reasons'][0][:70]}...")

import json  # noqa: E402
hist = json.loads((root / "tests/fixtures/sweeparr_history/MANIFEST.json").read_text())
decoded = {}
skipped_early = []
for entry in hist["commits"]:
    tt = firmware.decode_tables((root / "tests/fixtures/sweeparr_history" / entry["fixture"]).read_text())
    if "sweepArr" in tt:
        aa = tt["sweepArr"]
        st = sorted({round(b - x, 6) for x, b in zip(aa, aa[1:])})
        decoded[entry["short"]] = (aa[0], aa[-1], st)
    elif entry["short"] in ("f02c485", "c7868aa", "ce2bbb8"):
        skipped_early.append(entry["short"])
claim(
    "sweepArr changed across Uncut Gem commits: 8225729 is 2806 to 2933 MHz in 1 MHz steps, "
    "61a6ad7 is 2670 to 3066.875 MHz in 3.125 MHz steps, and fe1c918 through fdc0fcb is "
    "2854 to 2885.75 MHz in 0.25 MHz steps; f02c485 to ce2bbb8 comment 2614 MHz in 4 MHz "
    "steps but have 127 rows and are not used as an axis",
    decoded.get("8225729") == (2806.0, 2933.0, [1.0])
    and decoded.get("61a6ad7") == (2670.0, 3066.875, [3.125])
    and decoded.get("fe1c918") == (2854.0, 2885.75, [0.25])
    and decoded.get("fdc0fcb") == (2854.0, 2885.75, [0.25])
    and skipped_early == ["f02c485", "c7868aa", "ce2bbb8"],
    f"decoded={decoded}; skipped_early={skipped_early}",
)

print(f"\n{sum(results)} of {len(results)} claims reproduced")
sys.exit(0 if all(results) else 1)
