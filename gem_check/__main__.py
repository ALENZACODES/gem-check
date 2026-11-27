"""Command line: python -m gem_check <command> ...

  decode  sweep_array.h            list every sweep table and its frequency range
  parse   serial.log sweep_array.h out.json [--table NAME] [--field value ...]
  fit     capture.json [--zero-field-split MHZ [--zero-field-split-err MHZ]] [--diamond-form single_crystal] [--min-field MT]
  check   capture.json [--light-off-steps 19,53,86,116]   level, drift, noise and dips; needs no axis
  simulate out.json [--table-file sweep_array.h --table NAME] [--b-mt 1.0] [--seed 0]
"""
import argparse
import json
import sys

from . import firmware, record, serial_log
from .diagnose import diagnose
from .fit import fit_sweeps
from .simulate import simulate_sweeps


def main(argv=None):
    ap = argparse.ArgumentParser(prog="gem_check")
    sub = ap.add_subparsers(dest="cmd", required=True)
    d = sub.add_parser("decode"); d.add_argument("header")
    p = sub.add_parser("parse"); p.add_argument("log"); p.add_argument("header"); p.add_argument("out")
    p.add_argument("--table", default="sweepArr")
    p.add_argument("--field", action="append", default=[], help="build detail as key=value")
    f = sub.add_parser("fit"); f.add_argument("capture"); f.add_argument("--zero-field-split", type=float); f.add_argument("--zero-field-split-err", type=float, default=0.0); f.add_argument("--diamond-form"); f.add_argument("--min-field", type=float, help="minimum field in mT, set before any run")
    c = sub.add_parser("check"); c.add_argument("capture"); c.add_argument("--light-off-steps")
    s = sub.add_parser("simulate"); s.add_argument("out"); s.add_argument("--table-file"); s.add_argument("--table", default="sweepArr4")
    s.add_argument("--b-mt", type=float, default=1.0); s.add_argument("--seed", type=int, default=0)
    a = ap.parse_args(argv)

    if a.cmd == "decode":
        tables = firmware.decode_tables(open(a.header).read())
        for name, fr in tables.items():
            if name in ("_skipped", "_notes"):
                print(name.strip("_") + ":", "; ".join(fr)); continue
            steps = [b - a for a, b in zip(fr, fr[1:])]
            note = "" if min(steps) > 0 else "  CHECK: odd steps, see notes"
            print(f"{name:18s} {fr[0]:9.3f} to {fr[-1]:9.3f} MHz, first step {steps[0]:.3f}{note}")
    elif a.cmd == "parse":
        tables = firmware.decode_tables(open(a.header).read())
        sweeps, rep = serial_log.parse_serial(open(a.log, errors="replace"))
        build = dict(kv.split("=", 1) for kv in a.field)
        build.setdefault("sweep_table", a.table)
        rec = record.make_record(sweeps, tables[a.table], **build)
        record.save(rec, a.out)
        print(json.dumps(rep))
    elif a.cmd == "fit":
        rec = record.load(a.capture)
        form = a.diamond_form or rec.get("build", {}).get("diamond_form", record.UNKNOWN)
        res = fit_sweeps(rec["sweeps"], rec["frequency_mhz"], a.zero_field_split, a.zero_field_split_err, diamond_form=form,
                         min_field_mt=a.min_field)
        res["capture_simulated"] = rec["simulated"]
        print(res["result_line"])
        print(json.dumps(res, indent=1))
    elif a.cmd == "check":
        rec = record.load(a.capture)
        base = [int(x) for x in a.light_off_steps.split(",")] if a.light_off_steps else None
        res = diagnose(rec["sweeps"], baseline_steps=base)
        res["capture_simulated"] = rec["simulated"]
        res["privacy_warnings"] = record.privacy_warnings(rec)
        print(json.dumps(res, indent=1))
    elif a.cmd == "simulate":
        if a.table_file:
            freqs = firmware.decode_tables(open(a.table_file).read())[a.table]
        else:
            freqs = [2614 + 4 * i for i in range(128)]
        sweeps, truth = simulate_sweeps(freqs, b_parallel_mt=a.b_mt, seed=a.seed)
        rec = record.make_record(sweeps, freqs, simulated=True,
                                 notes="SIMULATED, not a measurement. Truth: " + json.dumps(truth),
                                 sweep_table=a.table)
        record.save(rec, a.out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
