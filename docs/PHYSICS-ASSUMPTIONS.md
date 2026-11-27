# Physics assumptions

What Gem Check's fit assumes, what it leaves out, and what makes it refuse. References are in [REFERENCES.md](REFERENCES.md). A physicist has not yet reviewed this table; that review is planned.

## The model

Each NV axis class gives two dips near the zero field splitting D (about 2870 MHz at room temperature). For a field along that axis, at low field, Gem Check uses

splitting = sqrt(z² + (2γB)²), so B = sqrt(splitting² − z²) / 2γ, with γ = 28.025 MHz per mT,

where z is the splitting measured with no magnet. This is a low field approximation of the NV ground state Hamiltonian (Doherty et al. 2013) with all zero field effects folded into one number, z. In real ensembles the zero field shape comes from a spread of local electric fields and strain (Mittiga et al. 2018; Dolde et al. 2011), so z is a measured, setting specific number, not a physical constant. It also absorbs the temperature at the time it was measured (D moves about 74 kHz per kelvin, so a drift of about 3.4 K moves a dip one 0.25 MHz step), and in a joint fit it can trade off against the other parameters. Optical power also shifts the measured splitting: Ito et al. (2023) found that the ODMR splitting falls as optical power rises, then levels off at saturation, in both nanodiamonds and a single crystal. The no magnet splitting therefore only carries over to runs at the same light and microwave settings.

Two limits follow. First, the no magnet run is not zero field: the ambient field (Earth's field is about 0.05 mT, more near steel or electronics) is still in it, so z includes the ambient projection. Subtracting z in quadrature assumes the applied and ambient projections add in quadrature, which they do not; the cross term 2·B_applied·B_ambient is dropped. The estimate is only safe when the applied field is much larger than the ambient one. Second, the model holds only for a field mostly along one axis, well below the level where transverse fields bend the dips, and only for a single crystal diamond (see below).

Range: the firmware's `sweepArr` ends 15.75 MHz above 2870 MHz. That gives a calculated limit, where a dip centre lands on the last step, of about 0.56 mT if z is zero, and about 0.43 mT if z is 20 MHz: sqrt(15.75² − 10²) / 28.025 ≈ 0.43. The 20 MHz figure is what Stegemann et al. (2023) measured in their microcrystal, not an Uncut Gem value. This is not a demonstrated range, and the usable range is narrower: a fit needs the whole dip inside the window, D moves with temperature (about −74 kHz per K, Acosta et al. 2010) and shifts the window, and near zero field, strain and local electric fields can often dominate or remove the linear response in ensembles (Zheng et al. 2019; Mittiga et al. 2018), so the fit takes a minimum field set before the runs (`--min-field`). Coil runs use `sweepArr4` (see VALIDATION-PLAN.md).

The name `sweepArr` is the table the firmware's sweep code reads. Across published Uncut Gem commits it has pointed to different lists. Commits 8225729, 61a6ad7 and fe1c918 (through the current fdc0fcb) decode to 2806 MHz in 1 MHz steps, 2670 MHz in 3.125 MHz steps, and 2854 MHz in 0.25 MHz steps. Earlier commits (f02c485 to ce2bbb8) comment "starts at 2614, 128 steps, 4MHz", but those tables have 127 rows and are not used as an axis. The host paper (Carney and Kumaran, arXiv:2509.18329) describes a sweep from 2.614 GHz to 3.126 GHz in 4 MHz steps, and the Figure 3 caption gives the frequency as 2838 + n MHz. Neither matches the current table. Decodes are in `tests/test_firmware_history.py`.

One step in the splitting is Δf / 2γ. On the 4 MHz table that is about 0.07 mT, and only for a field along one NV axis when the splitting is much larger than the no-magnet splitting z. If z is 20 MHz, a 4 MHz step near a 24 MHz splitting is about 0.11 mT. This conversion does not apply to the current default 0.25 MHz table (one step in that splitting is about 0.0045 mT). The field change if one dip moves one 4 MHz step is Δf / γ, about 0.14 mT. These are unit conversions (`splitting_step_mt`, `one_dip_step_mt`). They are not an accuracy floor and not an acceptance threshold.

The same calculated-limit method applied to the 1 MHz table at commit 8225729 (2806 to 2933 MHz) gives about 2.2 mT if z is zero: the table ends 63 MHz above 2870 MHz, and 63 / 28.025 ≈ 2.25. One 1 MHz step in the splitting is about 0.018 mT. That wider window may be useful for coil runs, provided the whole dip stays inside the window. The current 0.25 MHz table only reaches about 0.43 to 0.56 mT, so a run with a 20 MHz no-magnet splitting may never reach the regime where the splitting is much larger than z. The 4 MHz table reaches farther but samples each dip sparsely; the published dips in the worked example are each one or two steps wide.

Decoding a firmware table gives the commanded frequency, the value the software programs. It does not by itself verify the microwave frequency delivered at the diamond. A later check of the delivered frequency, with its uncertainty, is a separate step. That check must not use the no-magnet (zero field) dip centre as a frequency reference: temperature (Acosta et al. 2010) and strain or electric shifts (Mittiga et al. 2018) move D and therefore the centre, while the splitting is first-order insensitive to a shift in D.

## Single crystal only

Reporting a field projection along one NV axis is a conservative restriction of the current method, not a general law of NV physics. The current model is only applied when the record's diamond is a single crystal, where the four axis classes have fixed directions. A single crystal is still not sufficient: the crystal holds up to four NV orientation families, and nothing in a sweep says which family a dip pair belongs to, so the reported value is a model dependent magnitude, with the orientation and the sign unresolved. Low cost builds often use microdiamond powder, where the axes point every way and each dip is a blend over all orientations. Gem Check therefore reports a field projection only when the record's `diamond_form` is `single_crystal`; for powders, nanodiamonds or an unknown form it reports the splitting when two resonances can be identified, and states why. A splitting can be ambiguous if transitions overlap or the axis is unknown.

## Coil series

For coil runs Gem Check does not subtract one z per run. `gem_check/coil.py` fits all currents of a series together with splitting = sqrt(z0² + (2γ(b0 + kI))²): z0 the zero field splitting, b0 the ambient projection, k the coil projection per mA. Splittings give only |b0 + kI|, so the sign of the projection is not known; k is reported as positive. Runs below a minimum field, set before the runs, are left out, and the fit refuses without one.

## Assumptions, exclusions and refusals

| Effect | How Gem Check treats it | Status |
|---|---|---|
| Frequency axis | Taken only from the decoded firmware table named in the record. No table, no fit. | Refused if unknown |
| Field along the axis | Reported as the magnitude of the field projection along an assumed NV axis class, single crystal only. Which class is unknown without the crystal orientation (Doherty et al. 2014). | Modelled, with the assumption stated |
| Four axis classes | Up to four dip pairs can appear (Schloss et al. 2018). One pair gives only a lower bound on total field strength. Overlapping pairs blend into one splitting. | Not modelled; limited if dips overlap by more than one linewidth |
| Transverse field | Mixes the spin states and bends the dips at higher field. Not in the model. | Excluded; the stated result is a component, not a vector |
| Zero field splitting from strain and electric fields | Removed in quadrature using a measured no magnet splitting z, which also holds the ambient field; the cross term is dropped. Coil series fit z0, ambient offset and slope together. | Limited if z is missing or the splitting is within twice the combined uncertainty of z |
| Light and microwave power | Broaden the dips and change contrast, and can change the zero field shape (Dréau et al. 2011). z only carries over at the same settings, so records store `light_source` and `microwave_setting`. | Assumed fixed within a session; stated with every result |
| Temperature | Moves D by about −74 kHz per kelvin (Acosta et al. 2010), shifting both dips together. The splitting is mostly unaffected; a temperature change during a sweep is not. | Not removed; stated with every result |
| Hyperfine structure (nitrogen 14) | About 2 MHz splitting inside each dip. In many of these builds that structure sits below the linewidth and is folded into the dip width. With 0.25 MHz steps, a low-strain single crystal may partly resolve the nitrogen 14 hyperfine triplet, which can bias a single Lorentzian centre. | Excluded; can bias a single Lorentzian if partly resolved |
| Dip line shape | Lorentzian. Lönard et al. (2026) suggest a Voigt profile for accuracy work. | Modelled; residual warning if the shape does not fit |
| Electronic artefacts | Dips that appear with light off, microwave off or no magnet are not resonances. | Checked against control runs; flagged |
| Noise | Statistical uncertainty from the fit, using the spread of repeated sweeps. | Refused below 5 sweeps or when the deepest dip is under 5 times the noise |
| Calibration error | Not included. Coil runs against a reference meter are a limited check of the fit, not a calibration. | Excluded; stated with every result |
| Diamond form | Powders have no single axis. | Splitting only unless `diamond_form` is `single_crystal` |

## What this means for a reported number

Three different numbers: fit precision (how reproducibly a dip position is estimated, which is all the stated uncertainty covers), sensitivity (the smallest field change resolved for a given measurement time, in T per root hertz; Barry et al. 2020) and absolute accuracy (agreement with the true field, including systematic errors; Lönard et al. 2026). A small fit residual says nothing about the other two.

A builder can check a reading for artefacts, drift and consistency between runs and builds. Checking absolute accuracy still needs a calibrated reference field, for example a characterised coil (Zikmund et al. 2015 describe one calibration method). A reference gaussmeter has its own offset and sits at a different position from the diamond, so the comparison carries the meter uncertainty, not only the fit uncertainty. Sensitivity (the smallest change resolved per root hertz), repeatability, and absolute error are different numbers, and Gem Check will report them separately once real sensors exist.

## Open question: the four dips in the published sweeps

The 25 published sweeps (Uncut Gem commit 46609ac) have dips at steps 19, 52, 86 and 118. An earlier version of this page (v0.3.6) argued that four evenly spaced dips cannot be a no magnet NV spectrum and so point to an artefact. That argument is withdrawn: a single crystal with the field along one NV axis gives four lines at D ± γB and D ± γB/3, which are evenly spaced. Read on `sweepArr`, the dips sit at 2858.75, 2867.0, 2875.5 and 2883.5 MHz, centred near 2871.2 MHz with an outer to inner splitting ratio of about 2.9, close to the 3 that pattern gives for about 0.44 mT. Spacing alone decides nothing.

What remains (`tests/test_real_published.py::test_four_dips_open_question`):

- Each dip is one or two steps wide. On `sweepArr` (0.25 MHz steps) that is at most 0.5 MHz, narrower than the about 2 MHz nitrogen 14 hyperfine spacing inside an NV line. On `sweepArr4` (4 MHz steps) it would be 4 to 8 MHz, a plausible linewidth. So width points to an artefact only if the device ran `sweepArr`, which is not recorded.
- The plot with the same dips is titled "led OFF no magnet", but its code says "led ON". Neither the light state nor the magnet is known.

- If the light really was off, there can be no ODMR signal, because the method needs the light to pump and read the spin. Any dips would then be electronic.
- If the dips are an NV quartet with the field along one axis, the outer splitting implies about 0.44 mT on `sweepArr` or about 7 mT on `sweepArr4` (low field formula, rough at 7 mT), about 9 or 140 times Earth's field. Either is hard to square with "no magnet".
- The inner pair of such a quartet holds three axis classes, so it would usually be deeper than the outer pair. Here the outer dips are 28.2 and 24.2 mV deep and the inner ones 20.9 and 35.5 mV, which fits neither pattern cleanly. This is a weak test, because contrast per axis depends on light and microwave polarisation.

A step by step version, with every number reproduced by a script, is in [WORKED-EXAMPLE.md](WORKED-EXAMPLE.md).

Status: open. Gem Check flags these dips because there is no light off run from the device, not because of their spacing. A light off and a microwave off run on a built sensor would settle it.
