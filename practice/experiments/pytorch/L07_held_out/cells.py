from pathlib import Path

import numpy as np
from scipy.sparse import csr_array
from scipy.sparse.csgraph import dijkstra

# the 8 cells NeuroData L07 downloaded: experiments/neurodata/L07_pipeline/cache/<root id>.npz
CACHE = Path(__file__).parents[2] / "neurodata" / "L07_pipeline" / "cache"
# the 8 real cells; the cache also holds NeuroData L07's 8 invented practice cells (...301 to ...308)
RIDS = [864691135479404742, 864691135686494647, 864691135939998724, 864691135975539779,
        864691135975633475, 864691136195284556, 864691136210344892, 864691136812081779]
PATHS = [CACHE / f"{rid}.npz" for rid in RIDS]


def cell_table(npz_path):
    """One cached cell -> feats (n, 2) and labels (n,), one row per axon or dendrite vertex."""
    sk = np.load(npz_path)
    vertices, edges = sk["vertices"], sk["edges"]            # x y z in nm; pairs of joined rows
    radius, compartment = sk["radius"], sk["compartment"]    # nm; 1 soma, 2 axon, 3 dendrite
    root = sk["root"].item()                                 # the soma's row

    ends = vertices[edges]                                   # (E, 2, 3): both ends of every edge
    seg = np.linalg.norm(ends[:, 0] - ends[:, 1], axis=1)    # every segment's length, nm
    N = len(vertices)
    G = csr_array((seg, (edges[:, 0], edges[:, 1])), shape=(N, N))
    path = dijkstra(G, directed=False, indices=root)         # path from the soma to every vertex, nm

    keep = ((compartment == 2) | (compartment == 3)) & np.isfinite(path)
    feats = np.column_stack([path[keep], radius[keep]]) / 1000     # nm -> µm
    labels = (compartment[keep] == 3).astype(np.int64)             # axon (2) -> 0, dendrite (3) -> 1
    return feats, labels


def load_cells(npz_paths):
    """Several cells stacked into one table."""
    tables = [cell_table(p) for p in npz_paths]
    feats = np.concatenate([f for f, _ in tables])
    labels = np.concatenate([l for _, l in tables])
    return feats, labels


if __name__ == "__main__":
    paths = PATHS
    print(len(paths), "cells")
    for p in paths:
        feats, labels = cell_table(p)
        print(p.stem, feats.shape, "axon", (labels == 0).sum(), "dendrite", (labels == 1).sum())
    feats, labels = load_cells(paths)
    print(feats.shape, labels.shape, labels.dtype)
    print(feats[:3].round(2), labels[:3])
    print("path µm  min/mean/max", feats[:, 0].min().round(1), feats[:, 0].mean().round(1), feats[:, 0].max().round(1))
    print("radius µm min/mean/max", feats[:, 1].min().round(3), feats[:, 1].mean().round(3), feats[:, 1].max().round(3))