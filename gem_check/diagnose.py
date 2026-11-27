"""Checks that need no frequency axis: level, drift, noise and narrow features.

These run on any capture, including one whose sweep table is UNKNOWN. They do
not say what a feature is. A dip in step space may be a resonance or an
electronic artefact; telling them apart needs the frequency axis and control
runs (light off, microwaves off).
"""
import numpy as np


def diagnose(sweeps, k_sigma=5.0, baseline_steps=None, tolerance_steps=2):
    """baseline_steps: feature steps seen in a light off run of the same device."""
    a = np.asarray(sweeps, dtype=float)
    n, m = a.shape
    level = a.mean(axis=1)
    step_std = a.std(axis=0, ddof=1) if n > 1 else np.zeros(m)
    mean = a.mean(axis=0)
    base = float(np.median(mean))
    noise = float(np.median(step_std)) / np.sqrt(n) if n > 1 else float("nan")
    # point to point read noise inside one sweep, robust to slow drift
    # (median absolute deviation of step differences, so the dips do not inflate it)
    d = np.diff(a, axis=1)
    mad = np.median(np.abs(d - np.median(d, axis=1, keepdims=True)), axis=1)
    read_noise = float(np.median(1.4826 * mad)) / np.sqrt(2)
    # features: runs of steps where the mean dips more than k_sigma single sweep read noise
    below = mean < base - k_sigma * read_noise
    features, i = [], 0
    while i < m:
        if below[i]:
            j = i
            while j + 1 < m and below[j + 1]:
                j += 1
            k = i + int(np.argmin(mean[i:j + 1]))
            depth = base - mean[k]
            features.append({"step": k, "width_steps": j - i + 1,
                             "depth_mv": round(float(depth), 2),
                             "depth_over_read_noise": round(float(depth / read_noise), 1),
                             "seen_in_sweeps": int(np.sum(a[:, k] < base - 0.5 * depth))})
            i = j + 1
        else:
            i += 1
    if baseline_steps is not None:
        for f in features:
            f["in_light_off_baseline"] = any(abs(f["step"] - b) <= tolerance_steps for b in baseline_steps)
    drift = float(level.max() - level.min())
    flags = []
    if drift > 10 * read_noise:
        flags.append("sweep level moves far more than the read noise: drift or a changing setup, "
                     "so averaging these sweeps mixes different conditions")
    if baseline_steps is None and features:
        flags.append("no light off baseline from this device: these dips cannot be told apart "
                     "from electronic artefacts")
    elif any(f.get("in_light_off_baseline") for f in features):
        flags.append("some dips sit where the light off reference also dips, so they may be electronic artefacts rather than NV resonances")
    return {
        "n_sweeps": n,
        "median_level_mv": round(base, 1),
        "sweep_level_range_mv": round(drift, 1),
        "median_step_std_mv": round(float(np.median(step_std)), 2),
        "read_noise_mv": round(read_noise, 2),
        "noise_of_mean_mv": round(noise, 3),
        "features": features,
        "flags": flags,
    }


def feature_frequencies(features, freqs_mhz):
    """Where each step-space feature would sit under a candidate axis."""
    return [{"step": f["step"], "freq_mhz": freqs_mhz[f["step"]],
             "width_mhz_about": round(f["width_steps"] * (freqs_mhz[1] - freqs_mhz[0]), 3)}
            for f in features]
