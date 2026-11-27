"""A capture record: raw sweeps plus everything needed to reanalyse them.

Any detail the builder did not give is stored as the string "UNKNOWN", never
guessed. Simulated data must say so in "simulated".
"""
import hashlib
import json
import re

SCHEMA_VERSION = "0.4-draft"  # see RECORD-FORMAT.md
UNKNOWN = "UNKNOWN"

BUILD_FIELDS = [
    "board_revision", "firmware_commit", "sweep_table", "diamond_source", "diamond_form",
    "light_source", "microwave_setting", "photodiode", "amplifier_gain", "shielding", "magnet_setup",
    "condition",  # e.g. "light_off_baseline", "no_magnet", "coil_current_mA=..."
    "temperature_c", "builder", "licence",
]


def make_record(sweeps, freqs_mhz=None, simulated=False, notes="", source=None, **build):
    unknown_keys = set(build) - set(BUILD_FIELDS)
    if unknown_keys:
        raise ValueError(f"unknown build fields: {sorted(unknown_keys)}")
    if freqs_mhz is not None and len(freqs_mhz) != len(sweeps[0]):
        raise ValueError("frequency axis length does not match sweep length")
    raw = json.dumps(sweeps, separators=(",", ":")).encode()
    return {
        "schema_version": SCHEMA_VERSION,
        "simulated": bool(simulated),
        "frequency_mhz": list(freqs_mhz) if freqs_mhz is not None else UNKNOWN,
        "units": {"signal": "mV (firmware average of analogReadMilliVolts)", "frequency": "MHz"},
        "build": {k: build.get(k, UNKNOWN) for k in BUILD_FIELDS},
        "source": source if source is not None else UNKNOWN,
        "n_sweeps": len(sweeps),
        "sweeps_sha256": hashlib.sha256(raw).hexdigest(),
        "sweeps": sweeps,
        "notes": notes,
    }


def save(record, path):
    with open(path, "w") as f:
        json.dump(record, f, indent=1)


def load(path):
    with open(path) as f:
        record = json.load(f)
    raw = json.dumps(record["sweeps"], separators=(",", ":")).encode()
    if hashlib.sha256(raw).hexdigest() != record["sweeps_sha256"]:
        raise ValueError("sweeps do not match their checksum")
    return record


_PRIVACY_PATTERNS = [
    ("an email address", re.compile(r"[\w.+-]+@[\w-]+\.[\w.]+")),
    ("a phone number", re.compile(r"\+?\d[\d ()-]{8,}\d")),
    ("map coordinates", re.compile(r"-?\d{1,3}\.\d{3,}\s*,\s*-?\d{1,3}\.\d{3,}")),
    ("a home folder or user name in a path", re.compile(r"(/home/|/Users/|C:\\Users\\)[^/\\\s]+", re.I)),
    ("a web link", re.compile(r"https?://\S+")),
]


def privacy_warnings(record):
    """Text a builder should look at before sharing a record.

    Checks the notes, every build field and a capture source for things that
    could identify a person or place. It warns; the builder decides. Published
    sources (with a repository) are expected to hold links and are skipped.
    """
    texts = {"notes": record.get("notes", "")}
    texts.update({f"build.{k}": v for k, v in record.get("build", {}).items()})
    src = record.get("source")
    if isinstance(src, str):
        texts["source"] = src
    out = []
    for where, text in texts.items():
        if not isinstance(text, str):
            continue
        for what, pat in _PRIVACY_PATTERNS:
            if pat.search(text):
                out.append(f"{where} looks like it holds {what}; check it before sharing")
    return out


def metadata_problems(record):
    """Inconsistencies that make a capture hard to reuse. Returns a list of
    messages; an empty list means none were found. load() still only checks
    the checksum, so old records stay readable.
    """
    problems = []
    sweeps = record.get("sweeps")
    if not isinstance(sweeps, list) or not sweeps:
        problems.append("sweeps is missing or empty")
        return problems
    n = record.get("n_sweeps")
    if n != len(sweeps):
        problems.append(f"n_sweeps is {n} but there are {len(sweeps)} sweeps")
    length = len(sweeps[0])
    if any(len(row) != length for row in sweeps):
        problems.append("sweeps do not all have the same length")
    freqs = record.get("frequency_mhz")
    if freqs != UNKNOWN and freqs is not None:
        if not isinstance(freqs, list):
            problems.append("frequency_mhz is neither UNKNOWN nor a list")
        elif len(freqs) != length:
            problems.append("frequency axis length does not match sweep length")
        elif any(not isinstance(x, (int, float)) for x in freqs):
            problems.append("frequency axis holds a non-numeric value")
    units = record.get("units") or {}
    freq_unit = units.get("frequency")
    if freq_unit != "MHz":
        problems.append(f"frequency unit is {freq_unit!r}, not MHz")
    if "signal" not in units:
        problems.append("signal unit is missing")
    if not isinstance(record.get("simulated"), bool):
        problems.append("simulated is not a boolean")
    form = (record.get("build") or {}).get("diamond_form")
    known_forms = {None, UNKNOWN, "single_crystal", "microdiamond_powder", "nanodiamond"}
    if form not in known_forms:
        problems.append(f"diamond_form {form!r} is not a recognised value")
    if "sweeps_sha256" in record:
        raw = json.dumps(record["sweeps"], separators=(",", ":")).encode()
        if hashlib.sha256(raw).hexdigest() != record["sweeps_sha256"]:
            problems.append("sweeps do not match their checksum")
    return problems
