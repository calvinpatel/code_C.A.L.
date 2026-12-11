import numpy as np

import pandas as pd

from scipy.sparse import csr_array
from scipy.sparse.csgraph import breadth_first_order, connected_components   # connected_components: idea 2

from caveclient import CAVEclient

np.set_printoptions(suppress=True)

# L04's invented skeleton: vertices x, y, z in nm; edges are pairs of rows in vertices
sk = {
    "vertices": np.array([
        [717000, 506000, 850000],   # 0  apical tip (left)
        [717000, 524000, 850000],   # 1  basal
        [728000, 526000, 850000],   # 2  axon tip
        [720000, 515000, 850000],   # 3  apical
        [720000, 520000, 850000],   # 4  soma
        [714000, 532000, 850000],   # 5  basal tip
        [720000, 510000, 850000],   # 6  apical fork
        [724000, 523000, 850000],   # 7  axon
        [723000, 506000, 850000],   # 8  apical tip (right)
        [714000, 528000, 850000],   # 9  basal
    ]),
    "edges": np.array([[6, 3], [4, 1], [2, 7], [9, 5], [3, 4],
                       [0, 6], [4, 7], [9, 1], [6, 8]]),
    "radius": np.array([600., 900., 250., 1200., 7000., 500., 1000., 300., 600., 700.]),
    "compartment": np.array([4, 3, 2, 4, 1, 3, 4, 2, 4, 3]),
    "root": 4,                       # the soma's row
}


def skeleton_to_swc(vertices, edges, radius, compartment, root):
    N = len(vertices)
    G = csr_array((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(N, N))
    order, pred = breadth_first_order(G, i_start=root, directed=False)

    if len(order) != N:
        raise ValueError("skeleton is not in one piece: reached %d of %d vertices" % (len(order), N))

    parent = pred + 1                    # parent's id (each vertex's id is its row + 1)
    parent[root] = -1                    # the soma has no parent

    table = np.zeros((N, 7))
    table[:, 0] = np.arange(N) + 1       # id
    table[:, 1] = compartment            # type 1 soma, 2 axon, 3 basal, 4 apical
    table[:, 2:5] = vertices / 1000      # x, y, z: nm -> µm
    table[:, 5] = radius / 1000          # radius:  nm -> µm
    table[:, 6] = parent                 # parent id
    return table[order]                  # rows in walk order: every parent before its children


def total_length(swc):
    ids = swc[:, 0].astype(int)
    row_of = np.full(ids.max() + 1, -1)
    row_of[ids] = np.arange(len(ids))
    child = swc[swc[:, 6] != -1]
    parent_pos = row_of[child[:, 6].astype(int)]
    d = child[:, 2:5] - swc[parent_pos, 2:5]
    return np.sqrt((d ** 2).sum(axis=1)).sum()


def n_tips(swc):
    ids = swc[:, 0].astype(int)
    row_of = np.full(ids.max() + 1, -1)
    row_of[ids] = np.arange(len(ids))
    parent_pos = row_of[swc[swc[:, 6] != -1, 6].astype(int)]
    n_children = np.bincount(parent_pos, minlength=len(swc))   # slot k: row k's children
    return int((n_children == 0).sum())                        # tips have none


swc = skeleton_to_swc(sk["vertices"], sk["edges"], sk["radius"], sk["compartment"], sk["root"])
print(len(swc), total_length(swc), n_tips(swc))


# merge error: another cell's axon touched row 9 and was grouped in
glued = np.array([[710000, 525000, 850000],   # 10
                  [706000, 522000, 850000],   # 11  tip
                  [718000, 531000, 850000],   # 12
                  [722000, 534000, 850000]])  # 13  tip
m_vertices = np.vstack([sk["vertices"], glued])     # stacks rows: (10, 3) on (4, 3) -> (14, 3)
m_edges = np.vstack([sk["edges"], [[9, 10], [10, 11], [9, 12], [12, 13]]])
m_radius = np.append(sk["radius"], [150., 150., 150., 150.])   # adds values at the end: (10,) -> (14,)
m_compartment = np.append(sk["compartment"], [3, 3, 3, 3])      # labelled basal, like row 9

merged = skeleton_to_swc(m_vertices, m_edges, m_radius, m_compartment, sk["root"])
print(len(merged), total_length(merged), n_tips(merged))


# split error: edge [3, 4] is gone
cut = np.delete(sk["edges"], 4, axis=0)   # removes row 4: (9, 2) -> (8, 2)
try:
    split = skeleton_to_swc(sk["vertices"], cut, sk["radius"], sk["compartment"], sk["root"])
    print(len(split), total_length(split), n_tips(split))
except ValueError as err:
    print("refused:", err)


# --------------------------------------------------------------------------
print("\n --- Core idea 2: a skeleton has to be one piece before it becomes an SWC ---")

# how many pieces is `cut` in?
N = len(sk["vertices"])
G = csr_array((np.ones(len(cut)), (cut[:, 0], cut[:, 1])), shape=(N, N))
n, labels = connected_components(G, directed=False)
print(n, labels)
print(np.arange(N)[labels != labels[sk["root"]]])

print("\n real cell")
client = CAVEclient("minnie65_public", version=1926)      # pinned (L05)
cell = 864691135572530981                                  # L04's real cell; current at v1926 (L05)
real = client.skeleton.get_skeleton(cell, output_format="dict")
real_v = np.asarray(real["vertices"])
real_e = np.asarray(real["edges"])

N_real = len(real_v)
G_real = csr_array((np.ones(len(real_e)), (real_e[:, 0], real_e[:, 1])), shape=(N_real, N_real))
print(connected_components(G_real, directed=False)[0])     # number of pieces
real_swc = skeleton_to_swc(real_v, real_e, np.asarray(real["radius"]),
                           np.asarray(real["compartment"]), real["root"])
print(real_swc.shape, total_length(real_swc))


# --------------------------------------------------------------------------
print("\n --- Core idea 3: the tables catch what a clean-looking skeleton can't ---")

# nucleus table (invented): one row per detected nucleus
nuc = pd.DataFrame({
    "id":         [300101, 300102, 300103, 300104, 300105, 300106],
    "pt_root_id": [864691135000000201, 864691135000000202, 0,
                   864691135000000204, 864691135000000205, 864691135000000202],
})
roots = nuc["pt_root_id"].to_numpy()
roots = roots[roots != 0]                          # 0: the nucleus sits where there's no cell
ids, counts = np.unique(roots, return_counts=True)
n_nuc = dict(zip(ids, counts))                     # root id -> number of nuclei on it

for rid in [864691135000000201, 864691135000000202, 864691135000000207]:
    print(rid, n_nuc.get(rid, 0))                  # .get(key, 0): gives 0 if the key isn't there
print(ids[counts >= 2])                            # every root id holding 2+ nuclei


print("\n real cell")
nuc_real = client.materialize.query_table("nucleus_detection_v0")
roots_real = nuc_real["pt_root_id"].to_numpy()
roots_real = roots_real[roots_real != 0]
ids_real, counts_real = np.unique(roots_real, return_counts=True)
n_nuc_real = dict(zip(ids_real, counts_real))


print(cell, n_nuc_real.get(cell, 0))

print(len(nuc_real))
print((counts_real >= 2).sum())


proof = client.materialize.query_table("proofreading_status_and_strategy")
print(len(proof))                                  # how many cells were proofread at all
mine = proof[proof["pt_root_id"] == cell]          # L05's mask filter
print(mine[["status_dendrite", "status_axon", "strategy_dendrite", "strategy_axon"]])   # a list of names picks those columns





