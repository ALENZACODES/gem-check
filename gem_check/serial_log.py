"""Parse Uncut Gem serial output.

From firmware/src/uncut-gem.ino: after start up the device prints "Let's cook...",
then for every sweep prints a line "LOOP" followed by 128 lines, each an integer
photodiode reading (an average of analogReadMilliVolts samples, in mV).
"""

SWEEP_LEN = 128


def parse_serial(lines):
    """Return (sweeps, report). Incomplete or corrupted sweeps are dropped and counted."""
    sweeps, current, in_sweep = [], [], False
    report = {"complete": 0, "dropped_incomplete": 0, "dropped_bad_line": 0, "other_lines": 0}
    for raw in lines:
        line = raw.strip() if isinstance(raw, str) else raw.decode("ascii", "replace").strip()
        if line == "LOOP":
            if in_sweep:
                report["dropped_incomplete"] += 1
            current, in_sweep = [], True
            continue
        if not in_sweep:
            if line:
                report["other_lines"] += 1
            continue
        try:
            current.append(int(line))
        except ValueError:
            report["dropped_bad_line"] += 1
            current, in_sweep = [], False
            continue
        if len(current) == SWEEP_LEN:
            sweeps.append(current)
            report["complete"] += 1
            current, in_sweep = [], False
    if in_sweep and current:
        report["dropped_incomplete"] += 1
    return sweeps, report
