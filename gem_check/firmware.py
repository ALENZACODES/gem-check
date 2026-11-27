"""Decode the ADF4351 register tables in Uncut Gem's firmware/src/sweep_array.h.

The sensor's serial output does not say which frequencies were swept. The
firmware picks them from a precomputed table of ADF4351 register values, and
sweep_array.h holds several tables. This module turns a table back into a list
of output frequencies so a capture can carry its own frequency axis.
"""
import re

HEADER_RE = re.compile(r"^[ \t]*byte[ \t]+(\w+)\[128\]\[6\]\[5\][ \t]*=[ \t]*\{", re.M)
ENTRY_RE = re.compile(r"\{\s*(\d+)\s*,\s*(0x[0-9A-Fa-f]+)\s*,\s*(0x[0-9A-Fa-f]+)\s*,"
                      r"\s*(0x[0-9A-Fa-f]+)\s*,\s*(0x[0-9A-Fa-f]+)\s*\}")


def _registers(row):
    regs = {}
    for m in ENTRY_RE.finditer(row):
        value = 0
        for byte in m.groups()[1:]:
            value = (value << 8) | int(byte, 16)
        regs[int(m.group(1))] = value
    return regs


def register_frequency_mhz(regs, ref_mhz=25.0):
    """Output frequency for one set of ADF4351 registers (datasheet field layout)."""
    r0, r1, r2, r4 = regs[0], regs[1], regs[2], regs[4]
    int_value = (r0 >> 15) & 0xFFFF
    frac = (r0 >> 3) & 0xFFF
    mod = (r1 >> 3) & 0xFFF
    r_counter = (r2 >> 14) & 0x3FF
    doubler = (r2 >> 25) & 1
    rdiv2 = (r2 >> 24) & 1
    rf_divider = 2 ** ((r4 >> 20) & 0x7)
    pfd = ref_mhz * (1 + doubler) / (r_counter * (1 + rdiv2))
    return pfd * (int_value + frac / mod) / rf_divider


MAX_ODD_STEPS = 2  # more drops than this and the decode is treated as wrong, not the table


def decode_tables(text, ref_mhz=25.0):
    """Return {array_name: [freq_mhz, ...]} for every table declared in the file.

    Only declarations that are not commented out count. Each table is read as
    the rows of register writes that follow its declaration. An entry whose
    register number is 6 means "skip", exactly as in send_sweep_step(), so the
    register state carries over from the row before. Tables that do not hold
    128 rows, start without registers 0, 1, 2 and 4, or decode to frequencies
    that go down at more than MAX_ODD_STEPS steps, are listed under "_skipped"
    with the reason and are never returned as an axis. A table with one or two
    odd steps (a drop or a repeat) is kept, and the steps are listed under
    "_notes" so they can be checked against the source.
    """
    tables, skipped, notes = {}, [], []
    headers = list(HEADER_RE.finditer(text))
    for n, h in enumerate(headers):
        name = h.group(1)
        stop = headers[n + 1].start() if n + 1 < len(headers) else len(text)
        body = text[h.end():stop]
        rows = []
        for line in body.splitlines():
            stripped = line.strip()
            if stripped.startswith("{{"):
                rows.append(stripped)
            elif stripped.startswith("}"):
                break
        state, freqs, problem = {}, [], None
        for row in rows:
            state.update({k: v for k, v in _registers(row).items() if k != 6})
            if not all(k in state for k in (0, 1, 2, 4)):
                problem = "first row does not set registers 0, 1, 2 and 4"
                break
            freqs.append(round(register_frequency_mhz(state, ref_mhz), 6))
        if problem is None and len(freqs) != 128:
            problem = f"{len(freqs)} rows instead of 128"
        if problem is None:
            drops = [i for i, (a, b) in enumerate(zip(freqs, freqs[1:]), start=1) if b < a]
            repeats = [i for i, (a, b) in enumerate(zip(freqs, freqs[1:]), start=1) if b == a]
            if len(drops) > MAX_ODD_STEPS:
                problem = (f"decoded frequency goes down at {len(drops)} steps {drops}; "
                           "this decode does not describe the table, so it is not used as an axis")
            elif drops or repeats:
                notes.append(f"{name}: steps {drops} go down and steps {repeats} repeat the previous frequency")
        if problem:
            skipped.append(f"{name}: {problem}")
            continue
        while name in tables:
            name = name + "_dup"
        tables[name] = freqs
    if skipped:
        tables["_skipped"] = skipped
    if notes:
        tables["_notes"] = notes
    return tables


def active_table(text, ref_mhz=25.0):
    """The table the firmware actually sweeps: the array named exactly sweepArr."""
    tables = decode_tables(text, ref_mhz)
    if "sweepArr" not in tables:
        raise ValueError("no complete table named sweepArr found")
    return tables["sweepArr"]
