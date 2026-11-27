"""Fit a series of coil runs as one model, instead of comparing each run with a meter.

For each coil current I the fitted dip splitting is modelled as

    splitting(I) = sqrt(z0**2 + (2 * gamma * (b0 + k * I))**2)

z0 is the zero field splitting (strain and local electric fields), b0 is the
ambient field's projection on the assumed NV axis (it is still there with the
coil off), and k is the coil's field projection per mA. The three are fitted
together across the whole series, so the ambient field is not folded into z0.
Splittings only give |b0 + k I|, so (b0, k) and (-b0, -k) fit equally well;
the result is reported with k >= 0.

Points whose fitted field is below a minimum field are left out, because near
zero field strain and electric fields make the response nonlinear. The minimum
is set by the physicist before any run; without one the fit refuses.

This is a test of the fit. It does not calibrate the sensor.
"""
import numpy as np
from scipy.optimize import curve_fit

from . import GAMMA_MHZ_PER_MT

MIN_POINTS = 4


def _model(i_ma, z0, b0, k):
    return np.sqrt(z0**2 + (2 * GAMMA_MHZ_PER_MT * (b0 + k * i_ma)) ** 2)


def fit_coil_series(currents_ma, splittings_mhz, splitting_errs_mhz, min_field_mt=None):
    if min_field_mt is None:
        return {"status": "refused", "reasons": [
            "no minimum field given: the physicist sets it before any coil run"]}
    i = np.asarray(currents_ma, float)
    s = np.asarray(splittings_mhz, float)
    e = np.asarray(splitting_errs_mhz, float)
    if len(set(i.tolist())) < MIN_POINTS + 1 or not (i.min() < 0 < i.max() or 0 in i):
        return {"status": "refused", "reasons": [
            f"need at least {MIN_POINTS + 1} different currents including zero or both signs"]}
    keep = np.ones(i.size, bool)
    for _ in range(3):
        if keep.sum() < MIN_POINTS:
            break
        span = np.ptp(i[keep]) or 1.0
        k0 = max(np.ptp(s[keep]) / (2 * GAMMA_MHZ_PER_MT * span), 1e-6)
        p0 = [max(s.min(), 0.1), 0.0, k0]
        try:
            popt, pcov = curve_fit(_model, i[keep], s[keep], p0=p0, sigma=e[keep], absolute_sigma=True,
                                   bounds=([0, -np.inf, -np.inf], [np.inf, np.inf, np.inf]), maxfev=20000)
        except (RuntimeError, ValueError) as exc:
            return {"status": "refused", "reasons": [f"coil fit did not converge: {exc}"]}
        field = np.abs(popt[1] + popt[2] * i)
        new_keep = field >= min_field_mt
        if (new_keep == keep).all():
            break
        keep = new_keep
    if keep.sum() < MIN_POINTS:
        return {"status": "refused", "reasons": [
            f"only {int(keep.sum())} runs are above the minimum field of {min_field_mt} mT; need {MIN_POINTS}"]}
    z0, b0, k = popt
    perr = np.sqrt(np.diag(pcov))
    if k < 0:
        b0, k = -b0, -k
    resid = (s[keep] - _model(i[keep], *popt)) / e[keep]
    dof = max(int(keep.sum()) - 3, 1)
    chi2 = float(np.sum(resid**2) / dof)
    out = {
        "status": "ok", "reasons": [],
        "z0_mhz": [round(float(z0), 4), round(float(perr[0]), 4)],
        "ambient_projection_mt": [round(float(b0), 5), round(float(perr[1]), 5)],
        "coil_projection_mt_per_ma": [round(float(k), 6), round(float(perr[2]), 6)],
        "reduced_chi2": round(chi2, 3),
        "runs_used": int(keep.sum()), "runs_below_minimum_field": int((~keep).sum()),
        "assumptions": [
            "one dip pair from one NV axis class in a single crystal diamond",
            "coil field and ambient field are uniform over the diamond and fixed during the series",
            "light and microwave settings fixed across the series",
            "a test of the fit, not a calibration",
        ],
    }
    if chi2 > 3:
        out.update(status="limited", reasons=[
            f"reduced chi2 {chi2:.1f}: the model does not describe these runs"])
    return out
