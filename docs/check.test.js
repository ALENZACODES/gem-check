// Checks that the browser version agrees with the Python results in examples/real_capture_report.txt
const fs = require("fs");
const path = require("path");
const G = require("./check.js");
const assert = require("assert");
const load = f => JSON.parse(fs.readFileSync(path.join(__dirname, "data", f), "utf8"));
const ref = load("qv-17d522b-light-off-plot-dips.json").dip_steps;

const pcb = G.diagnose(load("qv-46609ac-pcb-notebook.json").sweeps, ref);
assert.deepStrictEqual(pcb.features.map(f => f.step), [19, 52, 86, 118]);
assert.deepStrictEqual(pcb.features.map(f => f.depth_mv), [28.24, 20.88, 35.52, 24.2]);
assert.ok(pcb.features.every(f => f.in_light_off_baseline));
assert.strictEqual(pcb.read_noise_mv, 1.05);

const ck = G.diagnose(load("qv-676e291-checkpoint-notebook.json").sweeps);
assert.strictEqual(ck.features.length, 0);
assert.strictEqual(ck.sweep_level_range_mv, 212.2);
assert.ok(ck.flags[0].includes("drift"));

const log = ["Let's cook...", "LOOP", ...Array.from({ length: 128 }, (_, i) => String(1500 + i)), "LOOP", "1", "2"].join("\n");
const p = G.parseSerial(log);
assert.strictEqual(p.sweeps.length, 1);
assert.strictEqual(p.report.dropped_incomplete, 1);
const pcbLine = G.resultLine({ nSweeps: load("qv-46609ac-pcb-notebook.json").sweeps.length, table: "" });
assert.ok(pcbLine.includes("frequency table is missing"), pcbLine);

console.log("browser checks agree with the Python results");
