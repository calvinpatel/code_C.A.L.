"""Your L03 tracer, wrapped in functions so that it can trace any mask."""

import numpy as np
from scipy import ndimage
from scipy.sparse import csr_array
from scipy.sparse.csgraph import breadth_first_order
from scipy.spatial import KDTree
from skimage.morphology import skeletonize

from scope import UM


def clean(mask, smallest=20):
    """L02's cleanup: drop every piece with fewer than 20 pixels."""
    labels, n = ndimage.label(mask, structure=np.ones((3, 3)))
    keep = np.bincount(labels.ravel()) >= smallest
    keep[0] = False                                             # piece 0 is the background
    return keep[labels]


def trace(mask):
    """Mask -> SWC table: id, type, x, y, z, radius, parent. x and y in µm from the top-left corner.

    L03's walk stops at a gap, so here it starts again on every piece that is left.
    Each piece begins with a point whose parent is -1.
    """
    line = skeletonize(mask)
    radius_um = ndimage.distance_transform_edt(mask)[line] * UM
    points = np.argwhere(line)                                  # row, col of every centreline pixel
    N = len(points)
    edges = KDTree(points).query_pairs(r=1.5, output_type="ndarray")
    G = csr_array((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(N, N))

    order = []
    parent = np.full(N, -1)
    left = np.ones(N, dtype=bool)                               # points no walk has reached yet
    while left.any():
        start = np.flatnonzero(left)[0]
        reached, pred = breadth_first_order(G, i_start=start, directed=False)
        parent[reached] = pred[reached]
        parent[start] = -1
        left[reached] = False
        order.append(reached)

    table = np.zeros((N, 7))
    table[:, 0] = np.arange(N) + 1
    table[:, 1] = 3
    table[:, 2] = (points[:, 1] + 0.5) * UM
    table[:, 3] = (points[:, 0] + 0.5) * UM
    table[:, 5] = radius_um
    table[:, 6] = np.where(parent == -1, -1, parent + 1)
    return table[np.concatenate(order)]


def trace_score(swc, hand, near=1.0):
    """L03's two scores in µm: missed (hand trace we didn't find), extra (ours with no hand trace near it)."""
    d, _ = KDTree(swc[:, 2:4]).query(hand)
    missed = (d > near).sum() * 0.1                             # each hand point stands for 0.1 µm

    row_of = np.zeros(int(swc[:, 0].max()) + 1, dtype=int)
    row_of[swc[:, 0].astype(int)] = np.arange(len(swc))
    has_parent = swc[:, 6] != -1
    parent_row = row_of[swc[has_parent, 6].astype(int)]
    seg = np.zeros(len(swc))                                    # µm from each point to its parent
    seg[has_parent] = np.linalg.norm(swc[has_parent, 2:4] - swc[parent_row, 2:4], axis=1)

    d, _ = KDTree(hand).query(swc[:, 2:4])
    extra = seg[d > near].sum()
    return round(float(missed)), round(float(extra))
