# Physics assumptions

What Gem Check's fit assumes, what it leaves out, and what makes it refuse. References are in [REFERENCES.md](REFERENCES.md). A physicist has not yet reviewed this table; that review is planned.

## The model

Each NV axis class gives two dips near the zero field splitting D (about 2870 MHz at room temperature). For a field along that axis, at low field, Gem Check uses

splitting = sqrt(z² + (2γB)²), so B = sqrt(splitting² − z²) / 2γ, with γ = 28.025 MHz per mT,

where z is the splitting measured with no magnet. This is a low field approximation of the NV ground state Hamiltonian (Doherty et al. 2013) with all zero field effects folded into one number, z. In real ensembles the zero field shape comes from a spread of local electric fields and strain (Mittiga et al. 2018; Dolde et al. 2011), so z is a measured, setting specific number, not a physical constant.

## Assumptions, exclusions and refusals

| Effect | How Gem Check treats it | Status |
|---|---|---|
| Frequency axis | Taken only from the decoded firmware table named in the record. No table, no fit. | Refused if unknown |
| Field along the axis | Reported as one field component along one assumed NV axis class. Which class is unknown without the crystal orientation (Doherty et al. 2014). | Modelled, with the assumption stated |
| Four axis classes | Up to four dip pairs can appear (Schloss et al. 2018). One pair gives only a lower bound on total field strength. Overlapping pairs blend into one splitting. | Not modelled; limited if dips overlap by more than one linewidth |
| Transverse field | Mixes the spin states and bends the dips at higher field. Not in the model. | Excluded; the stated result is a component, not a vector |
| Zero field splitting from strain and electric fields | Removed in quadrature using a measured no magnet splitting z. | Limited if z is missing or the splitting is within twice the combined uncertainty of z |
| Light and microwave power | Broaden the dips and change contrast, and can change the zero field shape (Dréau et al. 2011). z only carries over at the same settings, so records store `light_source` and `microwave_setting`. | Assumed fixed within a session; stated with every result |
| Temperature | Moves D by about −74 kHz per kelvin (Acosta et al. 2010), shifting both dips together. The splitting is mostly unaffected; a temperature change during a sweep is not. | Not removed; stated with every result |
| Hyperfine structure (nitrogen 14) | About 2 MHz splitting inside each dip, below the linewidth of these builds. Folded into the dip width. | Excluded |
| Dip line shape | Lorentzian. Lönard et al. (2025, preprint) suggest a Voigt profile for accuracy work. | Modelled; residual warning if the shape does not fit |
| Electronic artefacts | Dips that appear with light off, microwave off or no magnet are not resonances. | Checked against control runs; flagged |
| Noise | Statistical uncertainty from the fit, using the spread of repeated sweeps. | Refused below 5 sweeps or when the deepest dip is under 5 times the noise |
| Calibration error | Not included. Coil runs against a reference meter are a limited check of the fit, not a calibration. | Excluded; stated with every result |

## What this means for a reported number

A builder can check a reading for artefacts, drift and consistency between runs and builds. Absolute accuracy still needs a calibrated instrument and a characterised coil (Zikmund et al. 2015 describe one calibration method). Sensitivity (the smallest change resolved per root hertz), repeatability, and absolute error are different numbers, and Gem Check will report them separately once real sensors exist.

## Open question

The four dips in the 25 published sweeps sit at steps 19, 52, 86 and 118, about 33 steps apart. The decode drops in `sweepArr2` (13, 46, 80, 113) and `sweepArr1` have similar spacing. Whether the dips follow a periodic synthesiser register pattern has not been tested.
