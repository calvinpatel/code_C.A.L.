import numpy as np
from scipy import ndimage
from skimage.morphology import skeletonize        # scikit-image is imported as skimage
from scipy.spatial import KDTree
from scipy.sparse import csr_array
from scipy.sparse.csgraph import breadth_first_order

from scope import UM, X0, Y0, hand_trace, take_picture

img, truth = take_picture()
smooth = ndimage.gaussian_filter(img.astype(float), 0.8)
mask = smooth > 100                                # L02's best pair: sigma 0.8, cut 100

labels, n = ndimage.label(mask, structure=np.ones((3, 3)))   # number the pieces
keep = np.bincount(labels.ravel()) >= 20                     # which pieces have 20+ pixels?
keep[0] = False                                              # piece 0 is the background
mask = keep[labels]

corners = np.ones((3, 3))                          # corner neighbours count as touching
line = skeletonize(mask)                           # (64, 64) True / False: the centreline
print("pixels:", mask.sum(), "->", line.sum())
print("pieces:", ndimage.label(line, structure=corners)[1])

dist = ndimage.distance_transform_edt(mask)        # (64, 64): distance to the nearest background pixel
print(mask[12, 17:22])                             # row 12, straight across the branch
print(dist[12, 17:22])

# the radius in µm at every centreline pixel, and only at those
radius_um = dist[line] * UM
print(len(radius_um), radius_um.mean())

points = np.argwhere(line)             # (101, 2): the row, col of every True pixel
print(points[:3])

edges = KDTree(points).query_pairs(r=1.5, output_type="ndarray")    # every pair of touching points
print(points.shape, edges.shape)
print(edges[0])

N = len(points)
G = csr_array((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(N, N))
order, pred = breadth_first_order(G, i_start=0, directed=False)    # start at point 0, the top pixel
print("reached", len(order), "of", N)
print(pred[:4])

table = np.zeros((N, 7))                       # id, type, x, y, z, radius, parent
table[:, 0] = np.arange(N) + 1                 # id = row + 1
table[:, 1] = 3                                # type 3 = dendrite
table[:, 2] = X0 + (points[:, 1] + 0.5) * UM   # x, from the column
table[:, 3] = Y0 + (points[:, 0] + 0.5) * UM     # YOURS: y
                                               # z stays 0: a flat picture has no depth
table[:, 5] = radius_um                        # YOURS: radius
table[:, 6] = pred + 1                         # the parent's id
table[0, 6] = -1                               # the start has no parent

swc = table[order]                             # parents before children, as in L04
print(swc.shape)
print(swc[:3])

hand = hand_trace()                                  # (548, 2): x, y in µm
near = 1.0                                           # µm: this close counts as the same branch

d, _ = KDTree(swc[:, 2:4]).query(hand)               # each hand point -> distance to our nearest point
missed = (d > near).sum() * 0.1                      # each hand point stands for 0.1 µm of branch
print("missed:", missed)

row_of = np.zeros(N + 1, dtype=int)
row_of[swc[:, 0].astype(int)] = np.arange(len(swc))  # id -> row in swc
parent_row = row_of[swc[1:, 6].astype(int)]

seg = np.zeros(len(swc))                             # µm from each point to its parent (the start has none)
seg[1:] = np.linalg.norm(swc[1:, 2:4] - swc[parent_row, 2:4], axis=1)
print("our length:", seg.sum())

d, _ = KDTree(hand).query(swc[:, 2:4])               # each of our points -> distance to the nearest hand point
extra = seg[d > near].sum()
print("extra:", extra)