import numpy as np

from scipy.sparse import csr_array
from scipy.sparse.csgraph import breadth_first_order

from caveclient import CAVEclient

np.set_printoptions(suppress=True)

# An invented skeleton, shaped like the dict MICrONS's skeleton service returns.
# vertices: x, y, z in nm. edges: pairs of row positions in `vertices`.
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

vertices = sk["vertices"]
edges = sk["edges"]
N = len(vertices)

print(vertices.shape, edges.shape)
print(edges[0])
print(vertices[edges[0]])            # gather both ends of edge 0

# --------------------------------------------------------------------------

print("\n --- Core idea 1 — What a skeleton is ---")
end_a = vertices[edges[:, 0]]                   # (9, 3): the first vertex of every edge
end_b = vertices[edges[:, 1]]                   # (9, 3): the second vertex of every edge
d = end_a - end_b                               # (9, 3): the arrow between them, in nm
seg = np.sqrt((d ** 2).sum(axis=1)) / 1000      # (9,): each arrow's length, nm -> µm

print(d[0])
print(seg)
print(seg.sum())

# --------------------------------------------------------------------------

print("\n --- Core idea 2 — The walk gives every parent ---")
root = sk["root"]
G = csr_array((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(N, N))
order, pred = breadth_first_order(G, i_start=root, directed=False)
print(order)
print(pred)

# Count how many vertices have no parent in pred.
print("Number of vertices with no parent:", np.sum(pred == -9999))

# List the soma's children: the vertex rows whose predecessor is root.
soma_children = np.arange(N)[pred == root]
print("Soma's children:", soma_children)

# --------------------------------------------------------------------------

print("\n --- Core idea 3 — From order and pred to an SWC ---")
def skeleton_to_swc(vertices, edges, radius, compartment, root):
    N = len(vertices)
    G = csr_array((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(N, N))
    order, pred = breadth_first_order(G, i_start=root, directed=False)

    parent = pred + 1                    # parent's id (every id is its row + 1)
    parent[root] = -1                    # the soma has no parent

    table = np.zeros((N, 7))             # N rows x 7 columns of 0.0, filled column by column
    table[:, 0] = np.arange(N) + 1       # id
    table[:, 1] = compartment            # type: 1 soma, 2 axon, 3 basal, 4 apical
    table[:, 2:5] = vertices / 1000      # x, y, z: nm -> µm
    table[:, 5] = radius / 1000          # radius:  nm -> µm
    table[:, 6] = parent                 # parent id
    return table[order]                  # rows in walk order: parents first


swc = skeleton_to_swc(sk["vertices"], sk["edges"], sk["radius"], sk["compartment"], sk["root"])
print(swc)


def total_length(swc):
    ids = swc[:, 0].astype(int)
    row_of = np.full(ids.max() + 1, -1)
    row_of[ids] = np.arange(len(ids))
    child = swc[swc[:, 6] != -1]
    parent_row = row_of[child[:, 6].astype(int)]
    d = child[:, 2:5] - swc[parent_row, 2:5]
    seg = np.sqrt((d ** 2).sum(axis=1))
    return seg.sum()


print("Total length of the skeleton:", total_length(swc))

# --------------------------------------------------------------------------

print("\n --- a real MICrONS cell ---")
client = CAVEclient("minnie65_public")
CELL = 864691135572530981                # the MICrONS tutorial's example pyramidal cell
real = client.skeleton.get_skeleton(CELL, output_format="dict")
print(real["vertices"].shape, real["edges"].shape, real["root"])
print(np.unique(real["compartment"], return_counts=True))

real_swc = skeleton_to_swc(real["vertices"], real["edges"], real["radius"],
                           real["compartment"], real["root"])
print(real_swc.shape)
print(real_swc[0])
print(total_length(real_swc))

# the service's own SWC, already in µm: a pandas table (L05), .to_numpy() makes it an array
svc = client.skeleton.get_skeleton(CELL, output_format="swc")
print(total_length(svc.to_numpy()))

# does MICrONS write each edge child first?
Nr = len(real["vertices"])
Gr = csr_array((np.ones(len(real["edges"])), (real["edges"][:, 0], real["edges"][:, 1])),
               shape=(Nr, Nr))
_, real_pred = breadth_first_order(Gr, i_start=real["root"], directed=False)
print((real_pred[real["edges"][:, 0]] == real["edges"][:, 1]).all())



