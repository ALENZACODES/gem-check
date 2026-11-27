"""Read the dip positions off Quantum Village's published light off plot.

jupyter/uncut_measure_clean.ipynb (commit 17d522b) saves a plot titled
"led OFF no magnet" as an image output of cell 7. Only the image was
published, not the numbers, so this script finds the lowest blue pixel in each
column and reports where the line dips, in sweep steps (0 to 127). The plot's
first and last points are taken as steps 0 and 127. Expect about one step of
error. Needs Pillow:

    pip install pillow
    python scripts/digitise_light_off_plot.py
"""
import base64
import io
import json
import urllib.request

import numpy as np
from PIL import Image

COMMIT = "17d522b4e20ca558316c1eb0eefd54fb046a8d09"
PATH = "jupyter/uncut_measure_clean.ipynb"
URL = f"https://raw.githubusercontent.com/QuantumVillage/UncutGem/{COMMIT}/{PATH}"


def main():
    nb = json.loads(urllib.request.urlopen(URL).read())
    out = [o for o in nb["cells"][7]["outputs"] if "data" in o][0]
    im = np.asarray(Image.open(io.BytesIO(base64.b64decode(out["data"]["image/png"]))).convert("RGB")).astype(int)
    r, g, b = im[..., 0], im[..., 1], im[..., 2]
    line = (b > 150) & (r < 80) & (g > 90) & (g < 150)
    cols = np.where(line.any(axis=0))[0]
    x0, x1 = cols.min(), cols.max()
    low = np.array([np.where(line[:, c])[0].max() if line[:, c].any() else -1 for c in range(im.shape[1])])
    base = np.median(low[x0:x1 + 1])
    deep = [c for c in range(x0, x1 + 1) if low[c] > base + 60]
    groups = []
    for c in deep:
        if groups and c - groups[-1][-1] <= 3:
            groups[-1].append(c)
        else:
            groups.append([c])
    steps = []
    for gp in groups:
        if len(gp) < 3:
            continue  # single pixel columns are noise spikes, not dips
        c = gp[int(np.argmax(low[gp]))]
        steps.append(round(float((c - x0) / (x1 - x0) * 127)))
    print(json.dumps({"dip_steps": steps}))
    return steps


if __name__ == "__main__":
    main()
