# Changes

## 0.3.13

- Physics notes: optical power can shift the measured splitting (Ito et al. 2023: the ODMR splitting falls as optical power rises, then levels off), so a no magnet baseline only carries over at the same light and microwave settings. A reference gaussmeter has its own offset and sits at a different position from the diamond; both enter the comparison uncertainty. The Lorentzian versus Voigt note and the default table's calculated cap of about 0.56 mT were already stated; they stay in the notes for the reviewer.

## 0.3.12

- The browser page loads one published Quantum Village sweep on open and shows its short result line, so a reviewer can see a refusal without clicking.
- Validation plan: the dropped quadrature cross term 2·B_applied·B_ambient is stated explicitly; a coil comparison is a limited accuracy check, not a calibration. (PHYSICS-ASSUMPTIONS.md already noted the cross term.)

## 0.3.11

- Physics notes: a delivered-frequency check must not use the no-magnet dip centre, which moves with temperature and strain; the splitting is first-order insensitive to a shift in D. With 0.25 MHz steps, a low-strain single crystal may partly resolve the nitrogen 14 hyperfine triplet and bias a single Lorentzian. The 1 MHz table at commit 8225729 has a calculated limit of about 2.2 mT if z is zero (same method as the 0.56 mT figure), with about 0.018 mT per splitting step. Near zero field, strain and electric terms can often dominate in ensembles, rather than always doing so.
- Validation plan: captures record microwave and laser (or LED) power; the reference meter is zeroed and its zero offset is recorded, because at sub-mT fields that offset can be close to the error limit. The Lorentzian versus Voigt note, the hyperfine warning and the table window versus step figures are listed for the reviewer.

## 0.3.10

- Every fit result now carries a short `result_line`: what was found or refused, and what to measure next. The command line prints it first; the browser page shows it; the worked example includes it.
- Physics notes: the 0.07 mT figure for a 4 MHz splitting step holds for a field along one NV axis when the splitting is much larger than the no-magnet splitting, and does not apply to the 0.25 MHz default table. Decoding a firmware table gives the commanded frequency, not a verified delivered frequency. The single crystal rule is stated as a conservative restriction of the current method. A splitting can be ambiguous if transitions overlap or the axis is unknown.
- Validation plan: the field error limit is defined as the largest allowed difference between each held out estimate and the predicted or reference value. Commanded and delivered frequency are listed as separate steps.

## 0.3.9

- New tests decode `sweepArr` at every Uncut Gem commit that changed `firmware/src/sweep_array.h` (`tests/fixtures/sweeparr_history/`, AGPL excerpts). The name has pointed to different lists: 2806 MHz in 1 MHz steps (8225729), 2670 MHz in 3.125 MHz steps (61a6ad7), and 2854 MHz in 0.25 MHz steps from fe1c918 through the current fdc0fcb. Earlier commits (f02c485 to ce2bbb8) comment "starts at 2614, 128 steps, 4MHz", but those tables have 127 rows and are not used as an axis. The host paper's text (2.614 GHz to 3.126 GHz in 4 MHz steps) and Figure 3 caption (2838 + n MHz) both differ from the current table; that mismatch is documented in docs/PHYSICS-ASSUMPTIONS.md.
- Unit conversions are named functions: `splitting_step_mt` is one table step in the splitting (4 MHz is about 0.07 mT, Δf/2γ) and `one_dip_step_mt` is one dip moved one step (about 0.14 mT, Δf/γ). Neither is an accuracy floor or an acceptance threshold. The fit error budget now reports both, replacing `sweep_step_mt`, which used γ rather than 2γ.
- `record.metadata_problems` flags inconsistent metadata (n_sweeps, frequency axis length and units, unrecognised diamond form, checksum) without changing `load()` of existing records.
- Validation plan: the field error limit is set before testing from the table spacing, the model's range, a calibrated reference and pilot data, not from a step size alone. The plan names Earth field treatment, an orientation model (one NV axis is not compared with a gaussmeter magnitude) and that the number of held out runs that must pass is published first.

## 0.3.8

- Fit results carry an `outcome` that keeps reasons apart: estimate, missing_input, acquisition_failure, invalid_fit, inconclusive. Estimates carry an `error_budget`: fit precision and the sweep step in mT, with frequency axis, calibration and model error listed as not included.
- New docs/WORKED-EXAMPLE.md, written by examples/worked_example.py: one real published capture, its candidate axes, what each would imply, and why Gem Check refuses. A test checks the page matches its script.
- Physics notes on the four dips: a light off run cannot show ODMR; as an NV quartet the dips would imply about 0.44 mT or about 7 mT, both odd for "no magnet"; the inner and outer depths fit no clean pattern (weak test). Temperature: about 3.4 K moves a dip one 0.25 MHz step.
- Validation plan: field error limit defined, never tighter than one table step (about 0.14 mT on sweepArr4); outcomes and error budget reported separately; what is published with one sensor and no outside captures.
- All arXiv identifiers in REFERENCES.md checked against their titles on the arXiv API.

## 0.3.7

- Withdrawn: the 0.3.6 argument that four evenly spaced dips cannot be an NV spectrum. A single crystal with the field along one NV axis gives an evenly spaced quartet (D ± γB, D ± γB/3). The four published dips are an open question again; the remaining evidence is their width (1 or 2 steps) and the "led OFF" title against "led ON" code. See docs/PHYSICS-ASSUMPTIONS.md.
- Fit: optional minimum field (`min_field_mt`, CLI `--min-field`), set before the runs; result text says the projection is model dependent, that a single crystal is necessary but not sufficient, that the no magnet splitting absorbs strain and temperature, and that the uncertainty is fit precision only.
- Coil series: held out currents are predicted, not fitted, and must agree within a preset limit; a test checks the held out z scores are calibrated.
- Range wording: about 0.56 mT is a calculated table limit, not a demonstrated range; 20 MHz is Stegemann's measured value, used only as a condition.
- Validation plan names `sweepArr4` for coil runs and keeps reference meter values out of the fit.
- New `examples/notebook_comparison.py`: Uncut Gem's notebook steps and Gem Check on the same 25 published sweeps.
- Lönard et al. now cited as Physical Review Research 8, 013054 (2026), checked on Crossref.

## 0.3.6

- Fit: a field projection is reported only when `diamond_form` is `single_crystal` (new record field, format 0.4-draft; CLI `--diamond-form`). Output says "field projection along an assumed NV axis", magnitude only, and that the no magnet run still holds the ambient field.
- New `gem_check/coil.py`: fits a whole coil series for zero field splitting, ambient projection and coil slope together, above a minimum field set in advance; refuses without that minimum.
- Validation plan: the coil pass rule is now a set of conditions fixed before any run (baseline, geometry, reference uncertainty, minimum field, combined uncertainty), replacing "never above the meter's total".
- Claims: the sweepArr range note now also gives about 0.43 mT for a 20 MHz no magnet splitting.
- Tested the periodic dip question (see docs/PHYSICS-ASSUMPTIONS.md). Withdrawn in 0.3.7.

## 0.3.5

- Fit results now state one field component with its axis assumption, and that the no magnet splitting is a low field approximation valid only at the same light and microwave settings.
- Record format 0.3-draft: new optional `microwave_setting` field.
- New docs/PHYSICS-ASSUMPTIONS.md (what is modelled, excluded or refused); more references in docs/REFERENCES.md.

## 0.3.4

- Fit: optional uncertainty of the no magnet splitting (`--zero-field-split-err`), carried into the field error and the refusal floor. The splitting model is written out in the code and README.
- Validation plan: physics notes on the ambient field in no magnet runs, the one sided coil bound, a three axis reference meter, and checking any new sweep table.

## 0.3.3

- Claims script: two more checks (10 in all). The firmware's sweep code reads only `sweepArr`, and that table reaches fields along the NV axis up to only about 0.56 mT.
- Validation plan: the fixed dip versus artefact rule is always scored on held out sessions; the model only if labels suffice. Coil runs use a table that covers their field.
- Governance version 1: changes to the governance rules go through the same process, and two contributors can block them.

## 0.3.2

- Governance: a table of who decides what. Builders alone decide on their own records; two contributors can block a record format change; format 1.0 needs three contributors other than the maintainer; contributors rank priorities each quarter.
- `record.privacy_warnings`, also printed by `check`: flags emails, phone numbers, coordinates, home folders and links in notes and build fields before sharing.
- Validation plan: a coil run where the fit refuses is inconclusive, not a pass.
- Issue template for record format feedback.

## 0.3.1

- `scripts/reproduce_claims.py`: one command that reproduces every number in the README and prints PASS or FAIL for each; CI runs it. Last output in `examples/claims_output.txt`.
- Tests now decode the full published `sweep_array.h` (commit fdc0fcb, unchanged copy), not only an excerpt, so the `sweepArr2` and `sweepArr1` refusals are checked on the real file.
- Validation plan: no sensor fallback, physicist fallback (refuse only), coil rule within combined uncertainty, labels for the dip versus artefact model, overlapping dip pairs in an ensemble.

## 0.3.0

- Browser page (docs/, GitHub Pages): the axis free checks on Quantum Village's published sweeps or a pasted serial log, with no upload. `docs/check.test.js` checks it agrees with the Python results; CI runs it.
- Fit: no field without the no magnet splitting, and none when the splitting is within twice its uncertainty of that floor.
- Decoder: a table whose decoded frequency drops at more than two steps is refused as an axis (`sweepArr2`, `sweepArr1`); one or two odd steps are kept and listed (`sweepArr4`: 99, 104).
- README status now reads "working software prototype; no field measured yet".

## 0.2.2

- VALIDATION-PLAN.md: sweep table per capture and its field range, a one device minimum result, a coil pass rule that allows for the unknown NV axis angle (linear in current and never above the reference total), held out split by session, and the model's failure outcome.
- README: CI badge and the test count.

## 0.2.1

- Added VALIDATION-PLAN.md: control runs, coil reference runs with pass criteria, a bounded dip versus artefact model, and a four session physicist review.
- README credits the existing background subtraction notebook (Uncut Gem PRs #8 and #9).

## 0.2.0

- Added real data: sweeps printed in two of Quantum Village's published Uncut Gem notebooks, saved as records with their repository, commit and caveats (`data/real/`, rebuilt by `scripts/import_qv_notebooks.py`).
- Added `gem_check/diagnose.py` and the `check` command: level, drift, read noise and dips in step space, with no frequency axis needed, and a comparison with light off dip positions.
- Added the dip positions read from Quantum Village's published light off plot (`data/reference/`, `scripts/digitise_light_off_plot.py`).
- Added `examples/real_capture_report.py`, `examples/real_sweeps.png` and the SIMULATED axis figure `examples/axis_check.png`.
- Record format 0.2-draft: new `source` field. Wrote `RECORD-FORMAT.md`, `CONTRIBUTING.md` and `GOVERNANCE.md`.

## 0.1.0

- Firmware table decoder, serial parser, draft capture record, dip fit with refusals, SIMULATED sweeps, tests.
