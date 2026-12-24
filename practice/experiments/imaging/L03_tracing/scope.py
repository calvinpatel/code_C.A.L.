"""A pretend microscope: photographs one fork of a real neuron, so the right answer is known.

n1331.swc is neuron 1331 from the Yang Lab dataset (Park et al. 2025, NeuroMorpho.Org, CC BY 4.0),
the same file as in Dendrometer's fixtures. The trace is real. The picture is invented from it.
"""

from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).parent
UM = 0.5              # one pixel is 0.5 µm wide
N = 64                # the picture is 64 x 64 pixels, so 32 x 32 µm
X0, Y0 = -8.0, 19.0   # µm, the picture's top-left corner (the soma sits just above it)


def draw_truth():
    """(64, 64) of True / False: True where a pixel's centre lies inside a traced branch."""
    swc = np.loadtxt(HERE / "n1331.swc")
    ids = swc[:, 0].astype(int)
    row_of = np.full(ids.max() + 1, -1)
    row_of[ids] = np.arange(len(ids))

    rows, cols = np.mgrid[0:N, 0:N]        # every pixel's row number and column number
    x = X0 + (cols + 0.5) * UM             # every pixel centre, in µm
    y = Y0 + (rows + 0.5) * UM

    truth = np.zeros((N, N), dtype=bool)
    for child in swc[swc[:, 6] != -1]:
        parent = swc[row_of[int(child[6])]]
        ax, ay = parent[2:4]
        dx, dy = child[2:4] - parent[2:4]
        along = ((x - ax) * dx + (y - ay) * dy) / (dx**2 + dy**2 + 1e-12)
        along = np.clip(along, 0, 1)       # the closest spot on this segment, 0 = parent, 1 = child
        away = np.hypot(x - ax - along * dx, y - ay - along * dy)
        truth |= away <= child[5]          # inside the branch's radius
    return truth


def take_picture(seed=0):
    """img: (64, 64) uint8, 0 = black, 255 = white. truth: the pixels that really are neuron."""
    truth = draw_truth()
    glow = ndimage.gaussian_filter(truth.astype(float), 0.7)      # the lens softens edges a little
    noise = np.random.default_rng(seed).normal(0, 40, truth.shape)
    img = np.clip(40 + 120 * glow + noise, 0, 255).round().astype(np.uint8)
    return img, truth


def hand_trace(step=0.1):
    """(P, 2) x, y in µm: the hand trace inside the picture, as one point every 0.1 µm along it."""
    swc = np.loadtxt(HERE / "n1331.swc")
    ids = swc[:, 0].astype(int)
    row_of = np.full(ids.max() + 1, -1)
    row_of[ids] = np.arange(len(ids))

    pieces = []
    for child in swc[swc[:, 6] != -1]:
        a, b = swc[row_of[int(child[6])], 2:4], child[2:4]      # the segment's two ends
        n = max(int(round(np.hypot(*(b - a)) / step)), 1)       # how many 0.1 µm steps fit in it
        along = (np.arange(n) + 0.5) / n
        pieces.append(a + along[:, None] * (b - a))
    xy = np.concatenate(pieces)
    inside = (xy >= [X0, Y0]).all(axis=1) & (xy < [X0 + N * UM, Y0 + N * UM]).all(axis=1)
    return xy[inside]
