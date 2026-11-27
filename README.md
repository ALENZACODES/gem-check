# Gem Check

[![tests](https://github.com/ALENZACODES/gem-check/actions/workflows/tests.yml/badge.svg)](https://github.com/ALENZACODES/gem-check/actions/workflows/tests.yml)

Working software prototype; no field measured yet. Tools for saving and checking sweeps from [Uncut Gem](https://github.com/QuantumVillage/UncutGem), Quantum Village's open source NV diamond magnetometer. Not affiliated with or endorsed by Quantum Village.

I do not own an Uncut Gem yet. The real data here was captured and published by Quantum Village in their own notebooks. Every field value this repository fits comes from SIMULATED sweeps.

## In 30 seconds

Try the checks in a browser, on Quantum Village's published sweeps or your own serial log: **https://alenzacodes.github.io/gem-check/** (runs locally in the page, sends nothing).

![Real sweeps from Quantum Village's published notebooks](examples/real_sweeps.png)

Left: 25 real sweeps printed in Quantum Village's notebook at commit [46609ac](https://github.com/QuantumVillage/UncutGem/blob/46609ac6647e004eacf4ea2407486a27ae44f03a/hardware/PCB/Jupyter%20Notebook/UncutGem-SensorNotebook.ipynb). They show four sharp dips. The dotted lines mark the dips in a plot Quantum Village published with the title "led OFF no magnet" ([commit 17d522b](https://github.com/QuantumVillage/UncutGem/blob/17d522b4e20ca558316c1eb0eefd54fb046a8d09/jupyter/uncut_measure_clean.ipynb), cell 7). They sit on the same steps, within about two steps. That plot's cell code now says "led ON", so its light state is not certain. Right: 15 sweeps from a later notebook whose level moves by about 200 mV between sweeps.

What gem-check says about them (`examples/real_capture_report.txt`):

```
fit: refused: frequency axis is UNKNOWN: record which sweep table the firmware used
dips (step, depth mV, also in light off plot): (19, 28.24, True), (52, 20.88, True), (86, 35.52, True), (118, 24.2, True)
flags: some dips sit where the light off reference also dips, so they may be electronic artefacts rather than NV resonances
```

```
flags: sweep level moves far more than the read noise: drift or a changing setup, so averaging these sweeps mixes different conditions
```

Quantum Village's own notebooks already average sweeps and subtract a light off baseline (the background subtraction notebook by dbenoit1, Uncut Gem PRs #8 and #9). Gem Check builds on that by saving the axis and the control runs with the data.

Worked example, from input to refusal with every number reproduced: [docs/WORKED-EXAMPLE.md](docs/WORKED-EXAMPLE.md).

Same input, both pipelines: `examples/notebook_comparison.py` re-implements the notebook's averaging and axis on these 25 sweeps and runs Gem Check beside it (`examples/notebook_comparison.txt`). Both see the same four dips; the notebook reads them on the axis in its code, Gem Check refuses a fit because the table the device ran is not recorded. Whether the dips are NV lines or an artefact is an open question (docs/PHYSICS-ASSUMPTIONS.md).

That is the point of the project. A saved sweep without its frequency axis and its control runs cannot be turned into a field reading by anyone, including me. The tool says so instead of guessing.

## Findings, each backed by a test

One command reproduces every number below and prints PASS or FAIL for each: `python scripts/reproduce_claims.py` (output from the last run: [`examples/claims_output.txt`](examples/claims_output.txt)). It also runs in CI.

| Finding | Where it is checked |
|---|---|
| The firmware's sweep code (`adf4350.cpp`) reads only `sweepArr`, 2854 to 2885.75 MHz in 0.25 MHz steps, whose calculated limit is about 0.56 mT along an NV axis (about 0.43 mT if the no magnet splitting is 20 MHz). That is where a dip centre lands on the last step, not a demonstrated range. The published notebook plots against 2614 MHz plus 4 MHz per step, which matches `sweepArr4`. | `tests/test_gem_check.py` |
| In `sweepArr4`, step 99 encodes 3002 MHz (3010 expected) and step 104 repeats 3026 MHz (3030 expected). | `tests/test_gem_check.py` |
| On SIMULATED sweeps, using the commented axis instead of the decoded one moves the field estimate by up to about 0.05 mT near those steps, many times the error the fit reports. | `examples/axis_check.py`, `examples/axis_check.png` |
| In the real published sweeps, the four dips line up with the dips in the published light off plot. | `tests/test_real_published.py` |
| The later published sweeps drift far more than their read noise. | `tests/test_real_published.py` |
| Two tables in the published `sweep_array.h` (`sweepArr2`, `sweepArr1`) decode to frequencies that drop at four steps each, so the decoder refuses to use them as an axis. `sweepArr4` is kept, with steps 99 and 104 listed. | `tests/test_gem_check.py` (full published file, commit fdc0fcb) |
| The name `sweepArr` has pointed to different tables across Uncut Gem commits that changed `sweep_array.h`: 2806 MHz in 1 MHz steps, 2670 MHz in 3.125 MHz steps, and the current 2854 MHz in 0.25 MHz steps. Earlier comments of 2614 MHz in 4 MHz steps do not match a usable decode (127 rows). | `tests/test_firmware_history.py` |

![SIMULATED: effect of the sweepArr4 entries on a fit](examples/axis_check.png)

With the decoded axis a small bias (about 0.005 mT) remains above 5.1 mT. I have not explained it yet.

## What is here

| Part | What it does |
|---|---|
| `gem_check/firmware.py` | Decodes the ADF4351 register tables in `sweep_array.h` into frequencies, assuming a 25 MHz reference. With that value the first five tables match their comments, apart from the two entries above. |
| `gem_check/serial_log.py` | Parses the serial output, keeps complete sweeps and counts the ones it drops. |
| `gem_check/notebook_import.py` | Pulls printed sweeps out of saved notebook outputs. |
| `gem_check/record.py` | The capture record. See [RECORD-FORMAT.md](RECORD-FORMAT.md). |
| `gem_check/diagnose.py` | Checks that need no frequency axis: level, drift, read noise, dips by step, and whether a dip also appears in a light off run. |
| `gem_check/fit.py` | Weighted fit of one or two Lorentzian dips on a sloped baseline. Returns `ok`, `limited` or `refused`, always with reasons. |
| `gem_check/simulate.py` | Makes SIMULATED sweeps for tests. |
| `data/real/` | The two real records, with repository, path, commit and caveats. Rebuilt by `scripts/import_qv_notebooks.py`. |
| `data/reference/` | Dip steps read from the published light off plot image by `scripts/digitise_light_off_plot.py`. |

## What the fit refuses to do

It refuses or limits the result when there are fewer than 5 sweeps, the frequency axis is `UNKNOWN`, the deepest dip is under 5 times the noise of the mean, a dip sits at the edge of the sweep, the fit hits a parameter bound, or the two dips are closer than one linewidth.

When it reports a field, it is a model dependent magnitude of the field projection along an assumed NV axis, and only for a capture whose `diamond_form` is `single_crystal`; for powders or an unknown form it reports the splitting only. A single crystal is necessary, not sufficient: it holds up to four NV orientation families, and the sign of the projection is not known. With `--min-field` it also reports no field below a minimum set before the runs, since near zero field strain and electric fields remove the linear response. The dip pair is taken to come from one NV axis class, and which one is unknown without the crystal orientation. It comes from the dip splitting after removing, in quadrature, the splitting measured with no magnet. Without that no magnet splitting it reports no field, and it reports none when the splitting is within twice its uncertainty of that floor. A diamond with NVs along four directions gives up to four dip pairs; one pair gives only a lower bound on the field strength. The uncertainty is fit precision only; it is not sensitivity and not absolute accuracy. Every result carries an `outcome` (estimate, missing input, acquisition failure, invalid fit or inconclusive), and an estimate carries an `error_budget` that reports the table step in the splitting and in one dip as unit conversions (not an accuracy floor) and lists frequency axis, calibration and model error as not included. The no magnet splitting also absorbs strain and the temperature at the time it was measured. The no magnet splitting only carries over to runs at the same light and microwave settings, and the no magnet run is not zero field: the ambient field stays in it, so the quadrature subtraction is only safe when the applied field is much larger. Coil series are fitted as a whole instead (`gem_check/coil.py`: zero field splitting, ambient offset and coil slope together, above a minimum field, with held out currents predicted rather than fitted). The output lists these assumptions with every result. [docs/PHYSICS-ASSUMPTIONS.md](docs/PHYSICS-ASSUMPTIONS.md) sets out what is modelled, excluded or refused. The model is a low field approximation, splitting = sqrt(z² + (2γB)²), where z is the no magnet splitting and γ is about 28 MHz per mT, so B = sqrt(splitting² − z²) / 2γ; the uncertainty of z, if given (`--zero-field-split-err`), widens both the error and the refusal floor.

## Use

The test suite has 54 Python tests (`python -m pytest -q`), the claims script above, and a check that the browser page agrees with the Python results (`node docs/check.test.js`); GitHub Actions runs all three on every push.


```
pip install numpy scipy pytest
python -m pytest -q
python -m gem_check decode path/to/sweep_array.h
python -m gem_check parse serial.log path/to/sweep_array.h capture.json --table sweepArr --field board_revision=V2
python -m gem_check check data/real/qv-46609ac-pcb-notebook.json --light-off-steps 19,53,86,116
python -m gem_check fit capture.json --zero-field-split 6 --diamond-form single_crystal
python -m gem_check simulate SIMULATED.json --b-mt 1.0
```

## Limits and what is not done

- No capture of my own yet, and no real capture with a known frequency axis.
- The light off comparison uses dip positions read from a plot image, about one step of error. The image title says light off while the cell's code now says light on, and the device and firmware build are not stated.
- Only one dip pair is fitted. Four NV orientations, strain near zero field, drift and temperature are not handled.
- No reference checks against a coil or a gaussmeter.
- No review yet by someone who works on NV sensing.
- Several later tables in `sweep_array.h` decode with 126 or 127 rows, and two decode with drops; the decoder now refuses those. I have not checked them by hand against the hardware.

## Plan

[docs/REFERENCES.md](docs/REFERENCES.md) lists the published physics behind the fit and refusal rules. [VALIDATION-PLAN.md](VALIDATION-PLAN.md) sets out the control runs, coil reference runs, pass criteria, a bounded dip versus artefact model and the scope of the physicist review.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md) and [GOVERNANCE.md](GOVERNANCE.md). The record format is a draft to be settled with builders in public. Builders decide alone about their own records, two contributors can block a record format change (or a change to the governance rules), and format 1.0 needs three contributors other than me to agree. Nobody else has used these rules yet. To comment on the format, open a [record format feedback](https://github.com/ALENZACODES/gem-check/issues/new?template=record-format-feedback.md) issue.

## Licence

AGPL-3.0, the same licence as Uncut Gem. `tests/fixtures/sweep_array_excerpt.h`, `tests/fixtures/sweep_array_fdc0fcb.h`, `tests/fixtures/adf4350_fdc0fcb.cpp` and the excerpts in `tests/fixtures/sweeparr_history/` (unchanged copies or excerpts of the published files) and the records in `data/real/` come from Quantum Village's AGPL-3.0 repository and are credited to them.

John Khan, Toronto, Ontario.
