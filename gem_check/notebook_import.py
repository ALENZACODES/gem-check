"""Pull sweeps out of saved Jupyter notebook outputs.

Uncut Gem's own notebooks (for example hardware/PCB/Jupyter Notebook/
UncutGem-SensorNotebook.ipynb) contain a LiveGraph class whose reader thread
prints its list of 128 readings every time a new "LOOP" line arrives, before
reading the next sweep. Those printed lists are saved in the notebook's output
cells, so the published notebook holds real readings from a real device.

Caveats that travel with the data:
- each printed list is the previous sweep, printed just before it is replaced;
- the first list is the all zero placeholder and is dropped here;
- the reader keeps old values if a line fails to parse ("except: break"), so a
  printed list can mix two sweeps;
- the notebook does not say which sweep table the firmware used, so the
  frequency axis is UNKNOWN.
"""
import json
import re

LIST_RE = re.compile(r"\[([^\[\]]*)\]")


def sweeps_from_notebook(path, cell_index, output_index):
    nb = json.load(open(path))
    out = nb["cells"][cell_index]["outputs"][output_index]
    text = "".join(out["text"])
    sweeps, dropped = [], 0
    for body in LIST_RE.findall(text):
        try:
            vals = [int(x.strip().strip("'\"")) for x in body.split(",") if x.strip()]
        except ValueError:
            dropped += 1
            continue
        if len(vals) != 128 or max(vals) == 0:
            dropped += 1
            continue
        sweeps.append(vals)
    return sweeps, {"lists_found": len(LIST_RE.findall(text)), "kept": len(sweeps), "dropped": dropped}
