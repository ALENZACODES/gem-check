// Gem Check in the browser: the same axis free checks as gem_check/diagnose.py.
// No field is ever computed here. Licence: AGPL-3.0.
(function (root) {
  function median(a) {
    const s = Array.from(a).sort((x, y) => x - y);
    const n = s.length;
    if (!n) return NaN;
    return n % 2 ? s[(n - 1) / 2] : (s[n / 2 - 1] + s[n / 2]) / 2;
  }
  function mean(a) { let t = 0; for (const v of a) t += v; return t / a.length; }
  function std1(a) {
    const m = mean(a); let t = 0;
    for (const v of a) t += (v - m) * (v - m);
    return Math.sqrt(t / (a.length - 1));
  }

  // Serial output of uncut-gem.ino: a line "LOOP", then one integer per line.
  function parseSerial(text, length) {
    length = length || 128;
    const sweeps = []; let cur = null;
    const report = { complete: 0, dropped_incomplete: 0, dropped_bad_line: 0, other_lines: 0 };
    for (const raw of text.split(/\r?\n/)) {
      const line = raw.trim();
      if (!line) continue;
      if (line === "LOOP") {
        if (cur !== null && cur.length !== length) report.dropped_incomplete++;
        cur = []; continue;
      }
      if (cur === null) { report.other_lines++; continue; }
      if (/^-?\d+$/.test(line)) {
        cur.push(parseInt(line, 10));
        if (cur.length === length) { sweeps.push(cur); report.complete++; cur = null; }
      } else { report.dropped_bad_line++; cur = null; }
    }
    if (cur !== null && cur.length) report.dropped_incomplete++;
    return { sweeps, report };
  }

  function diagnose(sweeps, baselineSteps, kSigma, tol) {
    kSigma = kSigma || 5; tol = tol === undefined ? 2 : tol;
    const n = sweeps.length, m = sweeps[0].length;
    const level = sweeps.map(mean);
    const col = j => sweeps.map(s => s[j]);
    const stepStd = [], mu = [];
    for (let j = 0; j < m; j++) { const c = col(j); mu.push(mean(c)); stepStd.push(n > 1 ? std1(c) : 0); }
    const base = median(mu);
    const mads = sweeps.map(s => {
      const d = []; for (let j = 1; j < m; j++) d.push(s[j] - s[j - 1]);
      const md = median(d);
      return 1.4826 * median(d.map(v => Math.abs(v - md)));
    });
    const readNoise = median(mads) / Math.SQRT2;
    const below = mu.map(v => v < base - kSigma * readNoise);
    const features = [];
    for (let i = 0; i < m; i++) {
      if (!below[i]) continue;
      let j = i; while (j + 1 < m && below[j + 1]) j++;
      let k = i; for (let t = i; t <= j; t++) if (mu[t] < mu[k]) k = t;
      const depth = base - mu[k];
      const f = {
        step: k, width_steps: j - i + 1,
        depth_mv: Math.round(depth * 100) / 100,
        depth_over_read_noise: Math.round(depth / readNoise * 10) / 10,
        seen_in_sweeps: sweeps.filter(s => s[k] < base - 0.5 * depth).length,
      };
      if (baselineSteps) f.in_light_off_baseline = baselineSteps.some(b => Math.abs(f.step - b) <= tol);
      features.push(f);
      i = j;
    }
    const drift = Math.max(...level) - Math.min(...level);
    const flags = [];
    if (drift > 10 * readNoise) flags.push("sweep level moves far more than the read noise: drift or a changing setup, so averaging these sweeps mixes different conditions");
    if (!baselineSteps && features.length) flags.push("no light off baseline from this device: these dips cannot be told apart from electronic artefacts");
    else if (features.some(f => f.in_light_off_baseline)) flags.push("some dips sit where the light off reference also dips, so they may be electronic artefacts rather than NV resonances");
    return {
      n_sweeps: n,
      median_level_mv: Math.round(base * 10) / 10,
      sweep_level_range_mv: Math.round(drift * 10) / 10,
      read_noise_mv: Math.round(readNoise * 100) / 100,
      features, flags, mean: mu,
    };
  }

  // Short result for the browser page. Field fitting still runs in the Python package.
  function resultLine(opts) {
    const n = opts && opts.nSweeps || 0;
    if (!n) return "Result: no complete sweeps were found. Next: paste a serial log with LOOP blocks of 128 readings.";
    if (n < 5) return "Result: no field can be reported because there are too few sweeps to estimate noise. Next: record at least five complete sweeps.";
    if (!opts.table) return "Result: no field can be reported because the frequency table is missing. Noise, drift and dips can still be checked in step space. Next: record which firmware table ran.";
    return "Result: the browser checks noise, drift and dips only. Field fitting runs in the Python package and needs the no magnet splitting.";
  }

  const api = { parseSerial, diagnose, median, resultLine };
  if (typeof module !== "undefined" && module.exports) module.exports = api;
  else root.GemCheck = api;
})(this);
