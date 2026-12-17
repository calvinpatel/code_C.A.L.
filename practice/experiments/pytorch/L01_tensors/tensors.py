import numpy as np
import torch

# Columns: id, type, x, y, z, radius, parent   (x, y, z in voxels)
swc = np.array([
    [1, 1, 100, 200, 50, 6.0, -1],
    [2, 3, 104, 203, 50, 1.2,  1],
    [3, 3, 110, 209, 52, 0.9,  2],
    [4, 3,  96, 197, 49, 1.0,  1],
    [5, 3,  90, 190, 47, 0.8,  4],
    [6, 2, 112, 215, 53, 0.5,  1],
])

# -----------------------------------------------------------------------------
print("\n --- Core idea 1 — A tensor is an ndarray with two new powers ---")

t_copy = torch.tensor(swc)          # new tensor, its own block
t_share = torch.from_numpy(swc)     # new tensor, swc's block

print(t_copy.shape)
print(t_copy[:, 5])                 # radius column: same indexing as NumPy
print(t_copy[:, 2:5].mean(dim=0))   # mean x, y, z: dim= is NumPy's axis=

t_share[1, 5] = 0.0
print(swc[1, 5])                    # written through t_share
print(t_copy[1, 5])                 # the copy kept 1.2

# -----------------------------------------------------------------------------
print("\n --- Core idea 2 — float32 at the boundary ---")

xyz = torch.from_numpy(swc[:, 2:5]).float()   # float32, made where NumPy meets torch
w = torch.tensor([0.0, 1.0, 0.0])             # the y axis, float32 already

print(xyz.dtype, w.dtype)
print(xyz @ w)                                # each point's y, in voxels
print(np.shares_memory(xyz.numpy(), swc))     # did .float() keep swc's block?

r = torch.from_numpy(swc[:, 5])
s = r.float()
s[0] = 99.0
print(swc[0, 5])                    # still 6.0, because .float() made a new block
print(r.dtype, s.dtype)

