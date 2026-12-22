import numpy as np


def branch(rng, thickness):
    """One invented branch: 60 vertices, 5 µm apart. Its radius wobbles smoothly along the way."""
    path = np.arange(1, 61) * 5.0                                  # 5, 10, ... 300 µm from the soma
    wobble = 0.18 * np.sin(path / rng.uniform(25, 60) + rng.uniform(0, 6.28))
    radius = np.maximum(thickness * (1 - 0.2 * path / 300) + wobble, 0.03)
    return np.column_stack([path, radius])


def small_cells(seed=5, n_cells=4):
    """4 invented cells, each one axon (label 0) and one thicker dendrite (label 1)."""
    rng = np.random.default_rng(seed)
    feats, labels, cell = [], [], []
    for c in range(n_cells):
        size = rng.normal(1, 0.12)                                 # some cells are thicker all over
        for label, thickness in [(0, 0.32), (1, 0.60)]:
            feats.append(branch(rng, thickness * size))
            labels += [label] * 60
            cell += [c] * 60
    return np.concatenate(feats), np.array(labels), np.array(cell)