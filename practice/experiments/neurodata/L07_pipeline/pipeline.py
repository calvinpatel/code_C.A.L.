import json
import time
from pathlib import Path

import numpy as np
from scipy.sparse import csr_array
from scipy.sparse.csgraph import breadth_first_order
from concurrent.futures import ThreadPoolExecutor

HERE = Path(__file__).parent
OUT = HERE / "results"                 # one result file per cell
OUT.mkdir(exist_ok=True)
CACHE = HERE / "cache"                 # one downloaded skeleton per cell
CACHE.mkdir(exist_ok=True)
KEYS = ["vertices", "edges", "radius", "compartment", "root"]


# ---------- from L04 / L06 ----------
def skeleton_to_swc(vertices, edges, radius, compartment, root):
    N = len(vertices)
    G = csr_array((np.ones(len(edges)), (edges[:, 0], edges[:, 1])), shape=(N, N))
    order, pred = breadth_first_order(G, i_start=root, directed=False)
    if len(order) != N:
        raise ValueError("skeleton is not in one piece: reached %d of %d vertices" % (len(order), N))
    parent = pred + 1
    parent[root] = -1
    table = np.zeros((N, 7))
    table[:, 0] = np.arange(N) + 1
    table[:, 1] = compartment
    table[:, 2:5] = vertices / 1000
    table[:, 5] = radius / 1000
    table[:, 6] = parent
    return table[order]


def parent_pos_of(swc):                # row of each non-soma row's parent (NumPy L07's row_of)
    ids = swc[:, 0].astype(int)
    row_of = np.full(ids.max() + 1, -1)
    row_of[ids] = np.arange(len(ids))
    return row_of[swc[swc[:, 6] != -1, 6].astype(int)]


def total_length(swc):
    child = swc[swc[:, 6] != -1]
    return float(np.linalg.norm(child[:, 2:5] - swc[parent_pos_of(swc), 2:5], axis=1).sum())


def n_tips(swc):
    n_children = np.bincount(parent_pos_of(swc), minlength=len(swc))
    return int((n_children == 0).sum())


def n_branch(swc):
    n_children = np.bincount(parent_pos_of(swc), minlength=len(swc))
    return int((n_children >= 2).sum())


def measure(sk):
    swc = skeleton_to_swc(np.asarray(sk["vertices"]), np.asarray(sk["edges"]),
                          np.asarray(sk["radius"]), np.asarray(sk["compartment"]), int(sk["root"]))
    return {"n_rows": len(swc), "length_um": total_length(swc), "n_tips": n_tips(swc), "n_branch": n_branch(swc)}


# ---------- invented stand-in for the skeleton service ----------
sk = {
    "vertices": np.array([[690000, 505000, 850000], [705000, 500000, 850000], [700000, 510000, 850000],
                          [695000, 500000, 850000], [700000, 500000, 850000], [714000, 500000, 850000],
                          [690000, 500000, 850000], [700000, 505000, 850000], [690000, 495000, 850000],
                          [710000, 500000, 850000]]),
    "edges": np.array([[6, 3], [4, 1], [2, 7], [9, 5], [3, 4], [0, 6], [4, 7], [9, 1], [6, 8]]),
    "radius": np.array([300, 400, 250, 450, 5000, 300, 400, 350, 300, 350]),
    "compartment": np.array([4, 3, 2, 4, 1, 3, 4, 2, 4, 3]),
    "root": 4,
}
cut = {**sk, "edges": np.delete(sk["edges"], 4, axis=0)}    # L06's split: edge 4 = [3, 4] removed

CELLS = [864691135000000301 + k for k in range(8)]          # invented root ids …301 to …308
FAKE = {rid: sk for rid in CELLS}
FAKE[864691135000000303] = cut


def fetch_fake(rid):
    time.sleep(0.5)                                          # stand-in for the network wait
    return FAKE[rid]


def fetch_loud(rid):                                         # a fetch that says when it downloads
    print("    download", rid)
    return fetch_fake(rid)


def fetch_cached(rid, fetch):
    path = CACHE / f"{rid}.npz"                 # 1. this cell's cache file, e.g. cache/864691135000000301.npz
    if path.exists():                           # 2. downloaded on an earlier run?
        with np.load(path) as saved:            # 3. open the .npz
            return dict(saved)                  #    …read its arrays into a dict and return it (fetch is never called)
    sk = fetch(rid)                             # 4. not cached: call the download function we were handed
    np.savez(path, **{k: sk[k] for k in KEYS})  # 5. save five of its arrays to the cache file
    return sk                                   # 6. hand back the same dict the download returned


# ---------- the pipeline ----------
def run_cell(rid, fetch):
    path = OUT / f"{rid}.json"
    if path.exists() and json.loads(path.read_text())["status"] == "ok":    # only if status is "ok" do we skip; if "failed" we retry
        return "skipped"
    try:
        metrics = measure(fetch_cached(rid, fetch))
        result = {"root_id": rid, "status": "ok", **metrics}
    except (ValueError, OSError) as e:                                  # bad skeleton, or a failed download
        result = {"root_id": rid, "status": "failed", "error": f"{type(e).__name__}: {e}"}
    path.write_text(json.dumps(result))
    return result["status"]


if __name__ == "__main__":
    for p in OUT.glob("*.json"):        # delete old result files so every cell runs again
        p.unlink()
    t = time.perf_counter()
    with ThreadPoolExecutor(max_workers=8) as pool:
        futures = [pool.submit(run_cell, rid, fetch_fake) for rid in CELLS]
    for rid, f in zip(CELLS, futures):
        print(rid, f.result())
    print(f"{time.perf_counter() - t:.2f} s")


# if __name__ == "__main__":
#     rid = CELLS[0]
#     (CACHE / f"{rid}.npz").unlink(missing_ok=True)          # forget …301's cached skeleton
#     print("call 1")
#     first = fetch_cached(rid, fetch_loud)
#     print("call 2")
#     second = fetch_cached(rid, fetch_loud)
#     print(np.array_equal(first["vertices"], second["vertices"]), second["vertices"].shape)








