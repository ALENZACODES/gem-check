"""Fit the resonance dips in averaged sweeps and say plainly what the fit supports.

The result always has a "status":
  "ok"       two dips fitted; a field projection along an assumed NV axis is reported
             (single crystal diamonds only) with its assumptions
  "limited"  something was fitted but a field value is not supported (reasons given)
  "refused"  nothing defensible can be reported (reasons given)
A fit produces parameters. Turning them into a field is a separate step with
stated assumptions, and the reported uncertainty is statistical only.
"""
import numpy as np
from scipy.optimize import curve_fit

from . import GAMMA_MHZ_PER_MT, one_dip_step_mt, splitting_step_mt

MIN_SWEEPS = 5
MIN_SNR = 5.0
EDGE_STEPS = 2


def _model2(f, b0, b1, a1, c1, a2, c2, w):
    half = w / 2.0
    fm = f.mean()
    base = b0 + b1 * (f - fm)
    return base * (1 - a1 * half**2 / ((f - c1)**2 + half**2) - a2 * half**2 / ((f - c2)**2 + half**2))


def _model1(f, b0, b1, a1, c1, w):
    half = w / 2.0
    fm = f.mean()
    return (b0 + b1 * (f - fm)) * (1 - a1 * half**2 / ((f - c1)**2 + half**2))


SINGLE_CRYSTAL = "single_crystal"


# Each result also gets an "outcome", so different reasons for not reporting a field are kept apart:
#   estimate             a field projection is reported, with its error budget
#   missing_input        the capture lacks something the fit needs (axis, no magnet run, diamond form, sweeps)
#   acquisition_failure  the sweep itself is not good enough (noise, a dip at the edge)
#   invalid_fit          the dip model does not describe the sweep
#   inconclusive         the fit worked but cannot tell a field from zero or from the preset minimum
OUTCOMES = {
    "missing_input": ("complete sweeps", "frequency axis is UNKNOWN", "no splitting measured with no magnet", "diamond_form is"),
    "acquisition_failure": ("times the noise of the mean", "sits at the sweep edge"),
    "invalid_fit": ("did not converge", "parameter bound", "dips overlap"),
    "inconclusive": ("only one dip resolved", "within twice the combined uncertainty", "below the minimum field"),
}


def outcome_of(result):
    if result["status"] == "ok":
        return "estimate"
    text = " ".join(result.get("reasons", []))
    for name, keys in OUTCOMES.items():
        if any(k in text for k in keys):
            return name
    return "unclassified"


def result_line(result):
    """A short plain English line: the result, what is missing, and what to measure next."""
    reasons = " ".join(result.get("reasons") or [])
    if result.get("status") == "ok" and result.get("b_parallel_mt"):
        b, err = result["b_parallel_mt"]
        return (f"Result: an estimated field of {b} mT along an assumed NV axis "
                f"(fit precision {err} mT, not calibrated accuracy). "
                "Next: compare with a calibrated reference.")
    if "frequency axis is UNKNOWN" in reasons:
        return ("Result: no field can be reported because the frequency table is missing. "
                "Noise, drift and dips can still be checked in step space. "
                "Next: record which firmware table ran.")
    if "need at least" in reasons and "sweeps" in reasons:
        return ("Result: no field can be reported because there are too few sweeps to estimate noise. "
                "Next: record at least five complete sweeps.")
    if "no splitting measured with no magnet" in reasons:
        return ("Result: no field can be reported because the no magnet splitting was not given. "
                "Next: record a no magnet run at the same light and microwave settings.")
    if "diamond_form is" in reasons:
        split = result.get("splitting_mhz")
        split_txt = f" The splitting is {split[0]:.3f} MHz." if split else ""
        return ("Result: no field projection is reported; the current method only does so for a "
                "documented single crystal." + split_txt +
                " A splitting can be ambiguous if transitions overlap or the axis is unknown. "
                "Next: record the diamond form.")
    if "dips overlap" in reasons:
        return ("Result: no field can be reported because the dips overlap, so the splitting is not trustworthy. "
                "Next: record a clearer spectrum, or treat this run as inconclusive.")
    if "times the noise of the mean" in reasons:
        return ("Result: no field can be reported because the dips are too shallow relative to the noise. "
                "Next: improve contrast or collect more sweeps.")
    if "sits at the sweep edge" in reasons:
        return ("Result: no field can be reported because a dip sits at the edge of the sweep. "
                "Next: use a table that covers a wider range.")
    if "within twice the combined uncertainty" in reasons or "minimum field" in reasons:
        return ("Result: no field can be told from zero or from the preset minimum on this run. "
                "The result is inconclusive.")
    if reasons:
        return f"Result: no field can be reported. {reasons}"
    return "Result: the fit did not report a field."


def fit_sweeps(sweeps, freqs_mhz, zero_field_splitting_mhz=None, zero_field_splitting_err_mhz=0.0,
               diamond_form="UNKNOWN", min_field_mt=None):
    """See _fit_sweeps. Adds "outcome" and a short "result_line" to every result."""
    res = _fit_sweeps(sweeps, freqs_mhz, zero_field_splitting_mhz, zero_field_splitting_err_mhz,
                      diamond_form, min_field_mt)
    res["outcome"] = outcome_of(res)
    res["result_line"] = result_line(res)
    return res


def _fit_sweeps(sweeps, freqs_mhz, zero_field_splitting_mhz=None, zero_field_splitting_err_mhz=0.0,
                diamond_form="UNKNOWN", min_field_mt=None):
    """sweeps: list of equal length readings; freqs_mhz: list or "UNKNOWN".

    diamond_form: a field projection is only reported for "single_crystal". In a
    powder of randomly oriented micro or nanodiamonds there is no single NV axis,
    so only the splitting is reported. A single crystal is necessary, not
    sufficient: it holds up to four NV orientation families, and which family
    a dip pair belongs to is still an assumption.

    min_field_mt: the minimum field set for this setup before any run. Near zero
    field, strain and local electric fields remove the linear response (Zheng
    et al. 2019; Mittiga et al. 2018), so a projection below it is not reported.
    """
    reasons, warnings = [], []
    data = np.asarray(sweeps, dtype=float)
    if data.ndim != 2 or data.shape[0] < MIN_SWEEPS:
        return {"status": "refused", "reasons": [f"need at least {MIN_SWEEPS} complete sweeps to estimate noise"]}
    if isinstance(freqs_mhz, str):
        return {"status": "refused", "reasons": ["frequency axis is UNKNOWN: record which sweep table the firmware used"]}
    f = np.asarray(freqs_mhz, dtype=float)
    mean = data.mean(axis=0)
    sem = data.std(axis=0, ddof=1) / np.sqrt(data.shape[0])
    sem = np.where(sem > 0, sem, np.median(sem[sem > 0]) if np.any(sem > 0) else 1.0)
    step = float(np.median(np.diff(f)))

    # Baseline from the outer fifth of the sweep on each side
    k = max(3, f.size // 5)
    edge = np.r_[mean[:k], mean[-k:]]
    base_level = float(np.median(edge))
    depth = base_level - mean
    smooth = np.convolve(depth, np.ones(3) / 3, mode="same")
    i_min = int(np.argmax(smooth))
    noise_of_mean = float(np.median(sem))
    snr = float(smooth[i_min] / noise_of_mean) if noise_of_mean > 0 else 0.0
    if snr < MIN_SNR:
        return {"status": "refused", "snr": round(snr, 2),
                "reasons": [f"deepest dip is {snr:.1f} times the noise of the mean; need {MIN_SNR}"]}

    # Candidate second dip: deepest point at least ~2 linewidth guesses away
    guess_w = max(4 * step, 6.0)
    far = np.abs(f - f[i_min]) > guess_w
    i_two = int(np.argmax(np.where(far, smooth, -np.inf))) if np.any(far) else None
    two = i_two is not None and smooth[i_two] / noise_of_mean >= MIN_SNR
    if two:
        # A real second dip needs the signal to recover between the two minima
        lo_i, hi_i = sorted([i_min, i_two])
        valley = smooth[lo_i:hi_i + 1].min()
        two = valley < 0.5 * min(smooth[i_min], smooth[i_two])

    b0 = base_level
    try:
        if two:
            c1, c2 = sorted([f[i_min], f[i_two]])
            a = max(smooth[i_min], smooth[i_two]) / b0
            p0 = [b0, 0.0, a, c1, a, c2, guess_w]
            lo = [0, -np.inf, 0, f[0], 0, f[0], step / 2]
            hi = [np.inf, np.inf, 1, f[-1], 1, f[-1], f[-1] - f[0]]
            popt, pcov = curve_fit(_model2, f, mean, p0=p0, sigma=sem, absolute_sigma=True, bounds=(lo, hi), maxfev=20000)
            resid = (mean - _model2(f, *popt)) / sem
        else:
            p0 = [b0, 0.0, smooth[i_min] / b0, f[i_min], guess_w]
            lo = [0, -np.inf, 0, f[0], step / 2]
            hi = [np.inf, np.inf, 1, f[-1], f[-1] - f[0]]
            popt, pcov = curve_fit(_model1, f, mean, p0=p0, sigma=sem, absolute_sigma=True, bounds=(lo, hi), maxfev=20000)
            resid = (mean - _model1(f, *popt)) / sem
    except (RuntimeError, ValueError) as exc:
        return {"status": "refused", "snr": round(snr, 2), "reasons": [f"fit did not converge: {exc}"]}

    perr = np.sqrt(np.diag(pcov))
    if two and popt[3] > popt[5]:
        popt[[2, 3, 4, 5]] = popt[[4, 5, 2, 3]]
        perr[[2, 3, 4, 5]] = perr[[4, 5, 2, 3]]
    dof = max(1, f.size - len(popt))
    red_chi2 = float(np.sum(resid**2) / dof)
    out = {"snr": round(snr, 2), "reduced_chi2": round(red_chi2, 3), "step_mhz": step,
           "n_sweeps": int(data.shape[0]), "warnings": warnings}
    width, width_err = float(popt[-1]), float(perr[-1])
    if not np.all(np.isfinite(perr)) or np.any(perr[2:] == 0):
        return {**out, "status": "refused", "reasons": ["fit ran into a parameter bound; the dip model does not describe this sweep"]}
    out["fwhm_mhz"] = [round(width, 3), round(width_err, 3)]
    if step > width / 2:
        warnings.append(f"step {step} MHz is more than half the fitted linewidth; centres rest on few points")
    if red_chi2 > 3:
        warnings.append("residuals are larger than the noise; the dip shape model may be wrong")

    centers = [(popt[3], perr[3])] + ([(popt[5], perr[5])] if two else [])
    for c, _ in centers:
        if c - f[0] < EDGE_STEPS * step or f[-1] - c < EDGE_STEPS * step:
            reasons.append(f"a dip at {c:.2f} MHz sits at the sweep edge; widen the sweep")
    out["dip_centers_mhz"] = [[round(float(c), 4), round(float(e), 4)] for c, e in centers]

    if reasons:
        out.update(status="refused", reasons=reasons)
        return out
    if not two:
        out.update(status="limited", reasons=[
            "only one dip resolved: the splitting is below what this sweep can separate, "
            "so no field value is reported"])
        return out

    split = float(popt[5] - popt[3])
    split_err = float(np.hypot(perr[3], perr[5]))
    out["splitting_mhz"] = [round(split, 4), round(split_err, 4)]
    if split < width:
        out.update(status="limited", reasons=["dips overlap by more than one linewidth; splitting is not trustworthy"])
        return out
    if zero_field_splitting_mhz is None:
        out.update(status="limited", reasons=[
            "no splitting measured with no magnet was given: at low field the dips are split by strain "
            "alone, so counting the whole splitting as field would overstate it. Pass the no magnet "
            "splitting (CLI: --zero-field-split)"])
        return out
    z = float(zero_field_splitting_mhz)
    z_err = float(zero_field_splitting_err_mhz or 0.0)
    diff_err = (split_err**2 + z_err**2) ** 0.5
    if split - z < 2 * diff_err:
        out.update(status="limited", reasons=[
            f"splitting {split:.3f} MHz is within twice the combined uncertainty of the no magnet splitting "
            f"{z:.3f} MHz: no field can be told apart from zero"])
        return out
    if diamond_form != SINGLE_CRYSTAL:
        out.update(status="limited", reasons=[
            f"diamond_form is {diamond_form}: a field projection along one NV axis is only defined for a "
            "single crystal diamond. In a powder the NV axes point every way, so only the splitting is reported"])
        return out
    # splitting = sqrt(z**2 + (2 * gamma * B)**2), so B = sqrt(splitting**2 - z**2) / (2 * gamma)
    eff = max(split**2 - z**2, 0.0) ** 0.5
    b = eff / (2 * GAMMA_MHZ_PER_MT)
    b_err = (((split * split_err) ** 2 + (z * z_err) ** 2) ** 0.5 / eff / (2 * GAMMA_MHZ_PER_MT)
             if eff > 0 else float("nan"))
    if min_field_mt is not None and b < float(min_field_mt):
        out.update(status="limited", reasons=[
            f"estimated projection {b:.3f} mT is below the minimum field of {min_field_mt} mT set for this "
            "setup: near zero field strain and electric fields remove the linear response"])
        return out
    range_note = ("no minimum field was set: near zero field the response is not linear, so a small value is "
                  "not safe" if min_field_mt is None else f"above the preset minimum field of {min_field_mt} mT")
    out.update(status="ok", reasons=[],
               b_parallel_mt=[round(b, 5), round(b_err, 5)],
               error_budget={
                   "fit_precision_mt": round(b_err, 5),
                   "splitting_step_mt": round(splitting_step_mt(step), 4),
                   "one_dip_step_mt": round(one_dip_step_mt(step), 4),
                   "frequency_axis": "not included: taken from the recorded table; a wrong table changes the result entirely",
                   "calibration": "not included: needs a calibrated reference field",
                   "model": "not included: low field approximation; transverse field, strain spread and temperature drift are not modelled",
               },
               assumptions=[
                   "model dependent field projection along an assumed NV axis: a single crystal is required but not sufficient, since it holds up to four NV orientation families and which one gave this pair is assumed; the magnitude only, not its sign; a lower bound on total field strength",
                   "one dip pair; ensembles can show up to four pairs (eight dips)",
                   f"no magnet splitting of {z} MHz removed in quadrature (low field approximation with one splitting term); valid only if it was measured at the same light and microwave settings; it also absorbs strain and the temperature at that time",
                   "the no magnet run is not zero field: the ambient field (Earth's field is about 0.05 mT) stays in z, so if its projection shares the axis with the applied field, the quadrature subtraction leaves cross terms; the estimate is only safe when the applied field is much larger than the ambient one",
                   range_note,
                   "uncertainty is fit precision only: not sensitivity and not absolute accuracy; no calibration error included",
                   "temperature moves both dips together (about -74 kHz per K) and is not removed",
               ])
    return out
