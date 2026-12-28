"""A pretend microscope, L07 version: photographs any of 26 neurons.

0 to 19 are Dendrometer's fixtures, in neurons/. 20 to 25 are new, in new_neurons/.
The .swc files are from the Yang Lab (Park et al. 2025, NeuroMorpho.Org, CC BY 4.0).
The traces are real. The pictures are invented from them, so the right answer is known.
"""

from pathlib import Path

import numpy as np
from scipy import ndimage

HERE = Path(__file__).parent
NEURONS = sorted((HERE / "neurons").glob("*.swc")) + sorted((HERE / "new_neurons").glob("*.swc"))   # 26 paths
UM = 0.5              # one pixel is 0.5 µm wide
N = 512               # the picture is 512 x 512 pixels, so 256 x 256 µm, with the soma in the middle


def draw_truth(path):
    """(512, 512) of True / False: True where a pixel's centre lies inside a traced branch."""
    swc = np.loadtxt(path)
    ids = swc[:, 0].astype(int)
    row_of = np.full(ids.max() + 1, -1)
    row_of[ids] = np.arange(len(ids))

    soma = swc[swc[:, 6] == -1][0, 2:4]
    xy = (swc[:, 2:4] - soma) / UM + N / 2          # every point in pixels: column, row
    radius = swc[:, 5] / UM

    truth = np.zeros((N, N), dtype=bool)
    for child in np.flatnonzero(swc[:, 6] != -1):
        parent = row_of[int(swc[child, 6])]
        a, b, r = xy[parent], xy[child], radius[child]
        c0, r0 = np.clip(np.floor(np.minimum(a, b) - r - 1), 0, N).astype(int)
        c1, r1 = np.clip(np.ceil(np.maximum(a, b) + r + 1), 0, N).astype(int)
        if c0 >= c1 or r0 >= r1:
            continue                                # this piece lies outside the picture
        rows, cols = np.mgrid[r0:r1, c0:c1] + 0.5   # pixel centres near this piece
        dx, dy = b - a
        along = np.clip(((cols - a[0]) * dx + (rows - a[1]) * dy) / (dx**2 + dy**2 + 1e-12), 0, 1)
        away = np.hypot(cols - a[0] - along * dx, rows - a[1] - along * dy)
        truth[r0:r1, c0:c1] |= away <= r
    return truth


def take_picture(neuron, light=40):
    """neuron: 0 to 25. light: how much brighter than the background the neuron is painted.
    (L01 to L04 used 120. Today's 40 is dim: the noise SD is 40 too.)

    img: (512, 512) uint8, 0 = black, 255 = white. truth: True on the real neuron pixels.
    """
    truth = draw_truth(NEURONS[neuron])
    glow = ndimage.gaussian_filter(truth.astype(float), 0.7)      # the lens softens edges a little
    noise = np.random.default_rng(neuron).normal(0, 40, truth.shape)
    img = np.clip(40 + light * glow + noise, 0, 255).round().astype(np.uint8)
    return img, truth


def hand_trace(neuron, step=0.1):
    """(P, 2) x, y in µm from the picture's top-left corner: the hand trace, one point every 0.1 µm."""
    swc = np.loadtxt(NEURONS[neuron])
    ids = swc[:, 0].astype(int)
    row_of = np.full(ids.max() + 1, -1)
    row_of[ids] = np.arange(len(ids))
    soma = swc[swc[:, 6] == -1][0, 2:4]

    pieces = []
    for child in swc[swc[:, 6] != -1]:
        a = swc[row_of[int(child[6])], 2:4] - soma + N * UM / 2     # the segment's two ends, in µm
        b = child[2:4] - soma + N * UM / 2
        n = max(int(round(np.hypot(*(b - a)) / step)), 1)           # how many 0.1 µm steps fit in it
        along = (np.arange(n) + 0.5) / n
        pieces.append(a + along[:, None] * (b - a))
    xy = np.concatenate(pieces)
    inside = (xy >= 0).all(axis=1) & (xy < N * UM).all(axis=1)
    return xy[inside]


def score(mask, truth):
    """Your L02 scores for a mask: precision, recall, Dice."""
    hits = (mask & truth).sum()
    precision = hits / max(mask.sum(), 1)           # an empty mask scores 0, not an error
    recall = hits / truth.sum()
    dice = 2 * hits / (mask.sum() + truth.sum())
    return round(float(precision), 3), round(float(recall), 3), round(float(dice), 3)
