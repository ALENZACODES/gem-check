"""SIMULATED Uncut Gem style sweeps, for testing the analysis only.

Nothing here is a measurement. The model is deliberately simple: a flat
photodiode baseline with a slow slope, two Lorentzian dips placed at
D +/- sqrt(E^2 + (gamma * B_parallel)^2) (one NV orientation class), and
Gaussian read noise. Real ensembles show up to four dip pairs, and real
baselines drift; those cases are what real captures are for.
"""
import numpy as np

from . import GAMMA_MHZ_PER_MT, ZERO_FIELD_SPLITTING_MHZ


def lorentzian(f, center, fwhm):
    half = fwhm / 2.0
    return half ** 2 / ((f - center) ** 2 + half ** 2)


def simulate_sweeps(freqs_mhz, b_parallel_mt=0.0, strain_e_mhz=3.0, contrast=0.01,
                    fwhm_mhz=10.0, baseline_mv=1500.0, slope_mv_per_mhz=0.002,
                    noise_mv=4.0, n_sweeps=200, d_mhz=ZERO_FIELD_SPLITTING_MHZ, seed=0):
    f = np.asarray(freqs_mhz, dtype=float)
    half_split = np.sqrt(strain_e_mhz ** 2 + (GAMMA_MHZ_PER_MT * b_parallel_mt) ** 2)
    clean = baseline_mv + slope_mv_per_mhz * (f - f.mean())
    dips = lorentzian(f, d_mhz - half_split, fwhm_mhz) + lorentzian(f, d_mhz + half_split, fwhm_mhz)
    clean = clean * (1.0 - contrast * dips)
    rng = np.random.default_rng(seed)
    noisy = clean[None, :] + rng.normal(0.0, noise_mv, size=(n_sweeps, f.size))
    truth = {"simulated": True, "b_parallel_mt": b_parallel_mt, "strain_e_mhz": strain_e_mhz,
             "dip_centers_mhz": [d_mhz - half_split, d_mhz + half_split],
             "contrast": contrast, "fwhm_mhz": fwhm_mhz, "noise_mv": noise_mv, "seed": seed}
    return np.rint(noisy).astype(int).tolist(), truth
