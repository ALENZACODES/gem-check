# Validation plan (proposal)

How Gem Check would be tested on real hardware, what counts as passing, and what an NV physicist is asked to review. Nothing here has been done yet. The numbers are starting proposals for the physicist to change.

## 1. Own builds and control runs

Two sensors, built from the published V2 design. Every capture names its firmware commit and sweep table, and records microwave and laser (or LED) power, not only a generic settings field. Those settings stay fixed across a session and its control runs (line width, contrast and the no magnet splitting all change with power, and optical power can itself shift the measured splitting; Ito et al. 2023 found that the splitting falls as optical power rises, then levels off at saturation). The default table (`sweepArr`, 2854 to 2885.75 MHz, the only table the firmware's sweep code reads) has a calculated limit of about 0.56 mT along an NV axis, where a dip centre lands on the last step with D = 2870 MHz (about 0.43 mT if the no magnet splitting is 20 MHz, as Stegemann et al. 2023 measured in their microcrystal). This is not a demonstrated range: a fit needs the whole dip inside the window, D moves with temperature, and near zero field the response is not linear, so the usable range is narrower, so stronger magnet and coil runs use the 4 MHz table (`sweepArr4`) with its decoded axis, including the two entries that differ from the comment.

Minimum result if only one sensor works: one device with recorded axis, control runs and coil results or documented failures. Everything else in this plan builds on that. If no sensor works, the result is the tested software, the published build attempts and a plain statement that physical validation is unfinished.

| Run | Purpose | Pass |
|---|---|---|
| Light off, microwaves on | Electronic artefacts | Dips found here are marked as artefacts in later runs. |
| Light on, microwaves off | Optical and amplifier noise | Read noise and drift are recorded; no dips expected. |
| Light on, no magnet | Zero field shape | Either one dip near 2870 MHz or a strain split pair; the fit refuses a field near zero, as designed. |
| Light on, magnet at fixed distances | Dips that move with field | At least one dip pair whose splitting grows as the magnet comes closer. |

If a build fails these, the records are still published with the failure, and the second build or a builder's device is used.

## 2. Reference runs with a coil

Coil runs use `sweepArr4` (2614 to 3122 MHz in 4 MHz steps, with its decoded axis including the two entries that differ from the comment), because `sweepArr` only reaches a calculated limit of about 0.56 mT. Its coarse steps limit fit precision; if the physicist judges them too coarse, a finer table is written, decoded and tested like the published ones before any coil run. A coil driven at several currents (proposal: 5 currents plus zero, each repeated 3 times), with the coil field computed from its geometry and checked once with a reference meter.

The angle between the coil field and the NV axes is not known, so the fit cannot be expected to equal the coil field. The ambient field is also still there with the coil off, so the zero current run is not zero field.

How a series is analysed (`gem_check/coil.py`): all currents of one series are fitted together with splitting = sqrt(z0² + (2γ(b0 + kI))²), where z0 is the zero field splitting, b0 the ambient field's projection on the assumed axis and k the coil's projection per mA. Runs below a minimum field are left out, because near zero field, strain and electric fields can often, in ensembles, make the response nonlinear. The fit refuses without that minimum.

Conditions fixed before any coil run, with the physicist, and published first:

- a single crystal diamond (no projection is defined for a powder);
- the baseline: zero current runs at the same position, light and microwave settings, interleaved with the coil runs;
- the coil geometry, its field per mA at the diamond from geometry, and that value checked with a three axis reference meter, with the meter's stated accuracy, its zero offset (at sub-mT fields a Hall gaussmeter's zero offset can be close to the size of the error limit, so the reference is zeroed and that offset is recorded) and the probe's position, which is not the same as the diamond's;
- currents of both signs where the supply allows, each repeated, and which currents are held out: those runs are not used in the fit, and the fitted model must predict them (`held_out_currents` in `gem_check/coil.py`);
- the minimum field, and the combined uncertainty (fit, meter, coil geometry, ambient field and position) with its coverage factor;
- how the Earth's field and other background field are treated: zero current runs at the same position measure the ambient projection, and coil runs are compared as a change from that baseline, not as an absolute field;
- an orientation model: the NV fit reports a projection along one assumed axis, so it is not compared with the reference meter's total magnitude; the comparison is to the projection implied by the crystal and coil geometry, or is reported as inconclusive if that orientation is unknown;
- how many held out runs will be compared and how many must pass (proposal: every held out run must pass);
- the field error limit: the largest allowed difference, in mT, between each held out run's fitted projection and the value predicted from the coil model or compared with the calibrated reference. It is set before testing from the table step, the model's stated range, the calibrated reference uncertainty and pilot control data, not from a step size alone. For reference only, one step in the splitting on the 4 MHz table is about 0.07 mT (4 / (2 × 28.025)), and only for a field along one NV axis when the splitting is much larger than the no-magnet splitting; this does not apply to the 0.25 MHz default table. These figures are unit conversions, not an accuracy floor or an acceptance threshold;
- commanded versus delivered frequency: the decoded firmware table is the commanded frequency. A check of the microwave frequency delivered at the diamond, with its uncertainty, is a separate step and is recorded if it is made. That check must not use the no-magnet dip centre as a frequency reference, because a shift in D from temperature or strain moves the centre and is not first-order visible in the splitting;
- the pass rule: the fitted k agrees with the coil's projection per mA within the combined uncertainty for a projection angle the reviewer accepts as consistent, the model fits (reduced chi2 below an agreed value), and the published number of held out runs agree with the prediction within the preset limit. The reference meter values are used only for this comparison, never to fit the coil slope, so the check is not circular.

Every coil result is reported with its outcome kept separate (`outcome` in the fit output): estimate, missing input, acquisition failure, invalid fit or inconclusive. Fit precision is reported apart from frequency axis, calibration and model error (`error_budget`), which are listed as not included.

A refusal is not a pass. If the fit refuses at most currents, the coil test for that device is recorded as inconclusive and published with the reasons; it does not count as validation. A failed predeclared check is a valid result and is published as a failure.

A device that gives confident values breaking these conditions fails, and that result is published. A pass holds only over the tested range and for that device; it is not a calibration.

The gaussmeter comparison offered in Uncut Gem issue #2 would be an extra check if that offer still stands. It is not assumed.

## 3. Dip versus artefact test (always) and model (only if labels suffice)

The plain rule already in Gem Check: a dip that also appears in a light off run of the same device is treated as an artefact (`gem_check/diagnose.py`).

Firm deliverable: the fixed rule is scored on held out sessions of my own control and magnet runs, using the labels below, and the result is published whatever it is. The model is added only if there are enough labelled sessions.

The model: a small classifier on per dip features (width, depth, whether it moves with the magnet, whether it is present with the light off). Labels come from my own control runs: a dip present with the light off or the microwaves off is labelled artefact; a dip that moves as the magnet or coil current changes is labelled NV. It is trained on those runs and on simulated sweeps, and tested on held out sessions. It is built only if the control runs give enough labelled sessions; otherwise the plain rule stays and that is reported.

Held out runs are split by session (and by device once there are several), never by individual sweep, so the model cannot learn one session's noise. It runs on a computer; running it on the ESP32 is a stretch goal only if it beats the rule.

Pass: it beats the plain rule on held out sessions, measured as the share of dips labelled correctly. If it does not, that result is published. A test across devices is not planned for this year; it would wait until at least six devices have shared runs.

## 3b. Physics notes for the reviewer

- How the field comes out of the splitting: splitting = sqrt(z² + (2γB)²), with z the splitting in the no magnet run and γ about 28 MHz per mT, so B = sqrt(splitting² − z²) / 2γ (`gem_check/fit.py`). The uncertainty of z is carried into the error and the refusal floor.
- A "no magnet" run still sits in the ambient field (the Earth's field is about 0.05 mT), so z holds strain and ambient field together. Coil runs measure the change from the zero current run at the same position, not an absolute field.
- Subtracting the no magnet splitting in quadrature is only safe when the applied field is much larger than the ambient one. The dropped cross term 2·B_applied·B_ambient means that baseline does not fully remove the ambient field; the coil series fit above estimates the ambient projection instead. These runs are a limited accuracy check of the fit, not a calibration.
- "Total" from the reference meter assumes it reads all three axes; the meter quote must say so. A one-axis NV projection must not be scored against that total without an orientation model.
- Any new sweep table added for coil runs is decoded and checked the same way as the published ones before use, since two published tables already decode badly.
- A delivered-frequency check must not use the no-magnet dip centre, which moves with temperature and strain; the splitting does not, to first order.
- Dip fits are Lorentzian. A Voigt profile may be better for accuracy work (Lönard et al. 2026). With 0.25 MHz steps, a low-strain single crystal may partly resolve the nitrogen 14 hyperfine triplet and bias a single Lorentzian centre.
- Optical power can shift the measured splitting (Ito et al. 2023: the splitting falls as optical power rises, then levels off). Light power is recorded and held fixed across a session and its control runs.
- A reference gaussmeter has its own offset and sits at a different position from the diamond; both are recorded and enter the combined uncertainty.
- Table window versus step: the current 0.25 MHz table has a calculated limit of about 0.43 to 0.56 mT; the 1 MHz table at commit 8225729 has a calculated limit of about 2.2 mT if z is zero (63 MHz above 2870 MHz, divided by γ), with about 0.018 mT per splitting step. The 4 MHz table reaches farther but samples each dip sparsely.

## 4. Physicist review

A paid review in four sessions, each with a written note published in the repository. No reviewer has been approached yet; the rate needs a quote. If no reviewer is contracted, the fit stays in refuse only mode (no field values published as measurements) and records and control runs continue.

1. The fit model: dip shape, one versus several dip pairs, up to eight dips in an ensemble (four NV orientations whose pairs can overlap, so a two dip fit can blend them), strain near zero field.
2. Refusal rules: when a field value must not be reported.
3. Uncertainty: what the statistical error leaves out (projection angle, temperature drift of about 74 kHz per K, frequency axis errors) and how to state it.
4. The coil results and the final write up.

The reviewer can block a change to the fit or refusal rules until an objection is answered (see GOVERNANCE.md).

## 5. Done at the end of the year

- Record format 1.0, agreed in public issues.
- Coil reference results for every device that passed section 1, published with failures.
- Dataset 1.0 with a DOI.
- Everything in the report rebuilt from the repository with one script.

## 6. What can be published with one sensor and no outside captures

If only my own sensor works and no builder contributes a capture, the year still publishes, all under the same licences:

- every raw capture from that sensor, with its table, settings, temperature and light off, microwave off and no magnet runs;
- the predeclared coil conditions, the held out coil comparison and its result, pass or fail;
- the artefact rule's score on my held out sessions;
- the record format at its last draft, the refusal rules and the physicist's review notes;
- a worked example for each outcome, like docs/WORKED-EXAMPLE.md.

That is a one device result. It says nothing about other builds, and it is labelled that way.
