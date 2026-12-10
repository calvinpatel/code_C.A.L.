import threading
from functools import partial
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import numpy as np
from cloudvolume import CloudVolume
from matplotlib import pyplot as plt

HERE = Path(__file__).parent
L02 = HERE.parent / "L02_coords"          # holds L02's vol.cv

# --- stand-in cloud: serves the L02 folder over HTTP, logs every request ---
hits = []

class LoggingHandler(SimpleHTTPRequestHandler):
    def log_request(self, code="-", size="-"):   # runs once per answered request
        hits.append(f"{int(code)} {self.path}")
    def log_message(self, *args):                # silence the server's own printing
        pass

server = ThreadingHTTPServer(("localhost", 8765), partial(LoggingHandler, directory=L02))
threading.Thread(target=server.serve_forever, daemon=True).start()
# --------------------------------------------------------------------------

url = "precomputed://http://localhost:8765/vol.cv"

cv = CloudVolume(url, progress=False)               # open: metadata only
print(hits)
print(cv.volume_size, cv.chunk_size, cv.dtype)
print(np.prod(cv.volume_size) * cv.dtype.itemsize, "bytes in the whole volume")

hits.clear()
cut = cv[1000:1128, 2000:2128, 540]                 # one 128 x 128 patch
print(cut.shape, hits)

hits.clear()
section = cv[1000:1512, 2000:2512, 540]             # the whole section
print(section.shape, len(hits))

hits.clear()
row = cv[1000:1512, 2256, 540]
print(row.shape, len(hits))


em_url = "precomputed://https://bossdb-open-data.s3.amazonaws.com/iarpa_microns/minnie/minnie65/em"

em_cv = CloudVolume(em_url, progress=False)
print(em_cv.volume_size, em_cv.chunk_size, em_cv.dtype)
print(np.prod(em_cv.volume_size) * em_cv.dtype.itemsize, "bytes in the whole volume")

print(em_cv.bounds)

cx, cy, cz = em_cv.bounds.center().astype(int)
half = 128
em_cut = em_cv[cx-half:cx+half, cy-half:cy+half, cz]
print(em_cut.shape)

# plt.imshow(em_cut[:, :, 0, 0].T, cmap="gray")
# plt.show()


print("\n--- segmentation ids ---")
sec = np.array([[0, 0, 7, 7],
                [0, 5, 7, 7],
                [5, 5, 7, 0]], dtype=np.uint64)   # tiny invented section
ids, counts = np.unique(sec, return_counts=True)
print(ids)
print(counts)

DEND_ID = np.uint64(864691135000000101)            # invented, MICrONS-sized ids
AXON_ID = np.uint64(864691135000000102)

yy, xx = np.mgrid[0:512, 0:512]                    # y and x index of every pixel
dend = (xx - 128)**2 + (yy - 256)**2 <= 100**2     # L02's dendrite disk
axon = (xx - 384)**2 + (yy - 256)**2 <= 12**2      # L02's axon disk
seg = np.zeros((64, 512, 512), dtype=np.uint64)    # z, y, x; 0 = no cell
seg[:, dend] = DEND_ID
seg[:, axon] = AXON_ID

ids, counts = np.unique(seg, return_counts=True)
print(ids)
print(counts)
um3 = counts * (8 * 8 * 40) / 1e9                  # voxels x nm^3 per voxel -> um^3
print(um3)

seg_cv = CloudVolume("precomputed://https://storage.googleapis.com/iarpa_microns/minnie/minnie65/seg_m1300", progress=False)
seg_cut = seg_cv[cx-half:cx+half, cy-half:cy+half, cz]
print(seg_cut.dtype, seg_cut.shape)

ids, counts = np.unique(seg_cut, return_counts=True)
print(len(ids))