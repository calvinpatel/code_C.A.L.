from pathlib import Path

import json

import numpy as np
from numpy.random import default_rng
from cloudvolume import CloudVolume

HERE = Path(__file__).parent

# --- invented EM stand-in: a dendrite and an axon running straight down through all 64 sections ---
rng = default_rng(0)
em = rng.integers(80, 121, size=(64, 512, 512), dtype=np.uint8)  # (z, y, x), background 80–120

y = np.arange(512)[:, None]                          # (512, 1) row numbers
x = np.arange(512)                                   # (512,)  column numbers
dend = (y - 256) ** 2 + (x - 128) ** 2 <= 100 ** 2  # (512, 512): True within 100 px of (y 256, x 128)
axon = (y - 256) ** 2 + (x - 384) ** 2 <= 12 ** 2   # True within 12 px of (y 256, x 384)
em[:, dend | axon] += 120  # 2D mask on the last two axes: those spots, in every section -> 200–240
print(em.shape, em.dtype, em.min(), em.max())


print("\n--- core idea 1: index -> nanometres (every vector here is x, y, z) ---")
resolution = np.array([8, 8, 40])           # nm per voxel step (MICrONS public EM: real)
voxel_offset = np.array([1000, 2000, 500])  # global index of em's first voxel (invented)

idx = np.array([128, 256, 40])              # dendrite centre, counted inside em (we painted it there)
global_idx = voxel_offset + idx
nm = global_idx * resolution
print("global_idx:", global_idx)
print("nm:", nm)
print("µm:", nm / 1000)

def to_nm(idx):
    """Convert an index (x, y, z) to nanometres (x, y, z)."""
    return (voxel_offset + idx) * resolution

print(to_nm(np.array([384, 256, 40])))  # axon centre, counted inside em (we painted it there)


print("\n--- core idea 2: two spellings of one box ---")
print(em.shape, em.T.shape)
print(em[40, 256, 128], em.T[128, 256, 40])
print(np.shares_memory(em, em.T))

url = f"file://{HERE / 'vol.cv'}"
info = CloudVolume.create_new_info(
    num_channels=1, layer_type="image", data_type="uint8", encoding="raw",
    resolution=[8, 8, 40], voxel_offset=[1000, 2000, 500],    # x, y, z
    chunk_size=[128, 128, 16], volume_size=[512, 512, 64],    # x, y, z
)
cv = CloudVolume(url, info=info, compress=False)  # compress=False: plain chunk files
cv.commit_info()                                  # writes vol.cv/info
cv[:, :, :] = em.T                                # writes the chunks, x, y, z
v = cv[1128, 2256, 540]                           # GLOBAL x, y, z
print(v.shape, v[0, 0, 0, 0])
print(cv.bounds)

zyx = np.array([40, 300, 130])     # L01's em index: z, y, x
xyz = zyx[::-1]                    # same voxel, x, y, z
gx, gy, gz = voxel_offset + xyz    # global x, y, z, unpacked into three names
same = cv[gx, gy, gz]
print(same[0, 0, 0, 0], em[40, 300, 130])
print(to_nm(xyz))


print("\n--- ground: downsampling ---")
def halve_xy(a):
    """Average each 2 x 2 block over the first two axes; any later axis is untouched."""
    corners = [a[0::2, 0::2], a[1::2, 0::2], a[0::2, 1::2], a[1::2, 1::2]]
    return np.stack(corners).mean(axis=0).astype(np.uint8)


tiny = np.array([[10, 20, 30, 30],
                 [30, 40, 30, 30],
                 [0, 0, 200, 220],
                 [0, 0, 240, 220]], dtype=np.uint8)
print(tiny[0::2, 0::2])
print(np.stack([tiny[0::2, 0::2], tiny[1::2, 0::2], tiny[0::2, 1::2], tiny[1::2, 1::2]]).shape)
print(halve_xy(tiny))
print(em.T.shape, halve_xy(em.T).shape)


print("\n--- core idea 3: the resolution pyramid ---")
level = em.T                                  # mip 0, x, y, z
for mip in [1, 2, 3]:
    cv.add_scale((2 ** mip, 2 ** mip, 1))     # adds a scale to the info; factor is measured from mip 0
cv.commit_info()
for mip in [1, 2, 3]:
    level = halve_xy(level)                   # each level made from the one below it
    CloudVolume(url, mip=mip, compress=False)[:, :, :] = level

for mip in range(4):
    v = CloudVolume(url, mip=mip)             # same url, different level
    print(mip, v.resolution, v.volume_size, v.voxel_offset)

v0 = CloudVolume(url, mip=0)
v3 = CloudVolume(url, mip=3)
sec0 = v0[:, :, 540]
sec3 = v3[:, :, 540]
print(sec0.shape, sec0.nbytes)
print(sec3.shape, sec3.nbytes)

info = json.loads((HERE / "vol.cv" / "info").read_text())
for s in info["scales"]:
    print(s["key"], s["resolution"], s["size"], s["voxel_offset"], s["chunk_sizes"])

row = v0[:, 2256, 540][:, 0, 0, 0]            # (512,) brightness along x
bright = row > 160
half = len(row) // 2                          # dendrite left of the middle, axon right
print(row.shape, half)
print("dendrite nm:", bright[:half].sum() * v0.resolution[0])
print("axon nm:", bright[half:].sum() * v0.resolution[0])

row_v3 = v3[:, 282, 540][:, 0, 0, 0]          # (64,) brightness along x
bright_v3 = row_v3 > 160
half_v3 = len(row_v3) // 2
print(row_v3.shape, half_v3)
print("dendrite nm:", bright_v3[:half_v3].sum() * v3.resolution[0])
print("axon nm:", bright_v3[half_v3:].sum() * v3.resolution[0])