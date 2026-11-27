"""A capture record: raw sweeps plus everything needed to reanalyse them.

Any detail the builder did not give is stored as the string "UNKNOWN", never
guessed. Simulated data must say so in "simulated".
"""
import hashlib
import json

SCHEMA_VERSION = "0.2-draft"  # see RECORD-FORMAT.md
UNKNOWN = "UNKNOWN"

BUILD_FIELDS = [
    "board_revision", "firmware_commit", "sweep_table", "diamond_source",
    "light_source", "photodiode", "amplifier_gain", "shielding", "magnet_setup",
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
