"""Rebuild data/real/ from Quantum Village's published notebooks.

Downloads two notebooks from github.com/QuantumVillage/UncutGem at pinned
commits, pulls out the sweeps their reader printed, and saves them as capture
records with their source. Nothing is edited apart from dropping the all zero
placeholder list. Run from the repository root:

    python scripts/import_qv_notebooks.py
"""
import json
import urllib.request
from pathlib import Path

from gem_check import record
from gem_check.notebook_import import sweeps_from_notebook

REPO = "https://github.com/QuantumVillage/UncutGem"
RAW = "https://raw.githubusercontent.com/QuantumVillage/UncutGem"
COMMON_CAVEATS = [
    "Captured and published by Quantum Village, not by the gem-check author.",
    "Each list was printed by the notebook's reader thread just before it was replaced, so it is the previous sweep.",
    "The reader keeps old values when a line fails to parse, so a list can mix two sweeps.",
    "The notebook does not say which sweep table the device ran, or whether the light was on, or whether a magnet was near.",
    "Firmware published at this commit compiles sweepArr (2854 to 2885.75 MHz); the notebook plots against 2614 + 4 MHz per step. Which one the device used is not stated, so frequency_mhz is UNKNOWN.",
]
SOURCES = [
    {
        "out": "qv-46609ac-pcb-notebook.json",
        "path": "hardware/PCB/Jupyter Notebook/UncutGem-SensorNotebook.ipynb",
        "commit": "46609ac6647e004eacf4ea2407486a27ae44f03a",
        "commit_date": "2025-08-09T19:00:56Z",
        "commit_message": "updated for DEF CON 33",
        "cell": 1, "output": 2,
    },
    {
        "out": "qv-676e291-checkpoint-notebook.json",
        "path": "jupyter/.ipynb_checkpoints/UncutGem-SensorNotebook-checkpoint.ipynb",
        "commit": "676e2918e85dd8e6b7020973078b0376515cf0d5",
        "commit_date": "2025-11-20T20:02:10Z",
        "commit_message": "moved files",
        "cell": 1, "output": 2,
    },
]


def main(outdir="data/real"):
    Path(outdir).mkdir(parents=True, exist_ok=True)
    for s in SOURCES:
        url = f"{RAW}/{s['commit']}/{urllib.request.quote(s['path'])}"
        tmp = Path(outdir) / ".download.ipynb"
        tmp.write_bytes(urllib.request.urlopen(url).read())
        sweeps, report = sweeps_from_notebook(tmp, s["cell"], s["output"])
        tmp.unlink()
        source = {
            "kind": "published notebook output",
            "repository": REPO,
            "path": s["path"],
            "commit": s["commit"],
            "commit_date_utc": s["commit_date"],
            "commit_message": s["commit_message"],
            "url": f"{REPO}/blob/{s['commit']}/{urllib.request.quote(s['path'])}",
            "cell_index": s["cell"], "output_index": s["output"],
            "extraction": report,
            "caveats": COMMON_CAVEATS,
        }
        rec = record.make_record(
            sweeps, None, simulated=False, source=source,
            builder="Quantum Village (published notebook)",
            licence="AGPL-3.0, from Quantum Village's UncutGem repository",
            notes="Real readings from a real Uncut Gem, published by Quantum Village. Frequency axis UNKNOWN.",
        )
        record.save(rec, Path(outdir) / s["out"])
        print(s["out"], json.dumps(report))


if __name__ == "__main__":
    main()
