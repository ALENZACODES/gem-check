# Validation plan (proposal)

How Gem Check would be tested on real hardware, what counts as passing, and what an NV physicist is asked to review. Nothing here has been done yet. The numbers are starting proposals for the physicist to change.

## 1. Own builds and control runs

Two sensors, built from the published V2 design. For each, with the firmware commit and sweep table recorded:

| Run | Purpose | Pass |
|---|---|---|
| Light off, microwaves on | Electronic artefacts | Dips found here are marked as artefacts in later runs. |
| Light on, microwaves off | Optical and amplifier noise | Read noise and drift are recorded; no dips expected. |
| Light on, no magnet | Zero field shape | Either one dip near 2870 MHz or a strain split pair; the fit refuses a field near zero, as designed. |
| Light on, magnet at fixed distances | Dips that move with field | At least one dip pair whose splitting grows as the magnet comes closer. |

If a build fails these, the records are still published with the failure, and the second build or a builder's device is used.

## 2. Reference runs with a coil

A coil driven at several currents (proposal: 5 currents plus zero, each repeated 3 times), with the coil field computed from its geometry and checked once with a reference meter.

Pass, per device: the fitted field along the NV axis rises in a straight line with coil current, and each value agrees with the coil prediction times an unknown fixed projection factor within its stated uncertainty, or the fit refuses with a reason. A device that gives confident wrong values fails.

The gaussmeter comparison offered in Uncut Gem issue #2 would be an extra check if that offer still stands. It is not assumed.

## 3. Dip versus artefact model (machine learning, bounded)

The plain rule already in Gem Check: a dip that also appears in a light off run of the same device is treated as an artefact (`gem_check/diagnose.py`).

The model: a small classifier on per dip features (width, depth, whether it moves with the magnet, whether it is present with the light off), trained on simulated sweeps and on control runs from my own builds, tested on held out runs.

Pass: it beats the plain rule on held out runs, or the report says it does not. A test across devices waits until at least six devices have shared runs.

## 4. Physicist review

A paid review in four sessions, each with a written note published in the repository:

1. The fit model: dip shape, one versus several dip pairs, up to eight dips in an ensemble, strain near zero field.
2. Refusal rules: when a field value must not be reported.
3. Uncertainty: what the statistical error leaves out (projection angle, temperature drift of about 74 kHz per K, frequency axis errors) and how to state it.
4. The coil results and the final write up.

The reviewer can block a change to the fit or refusal rules until an objection is answered (see GOVERNANCE.md).

## 5. Done at the end of the year

- Record format 1.0, agreed in public issues.
- Coil reference results for every device that passed section 1, published with failures.
- Dataset 1.0 with a DOI.
- Everything in the report rebuilt from the repository with one script.
