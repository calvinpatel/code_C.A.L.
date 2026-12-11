import time
from concurrent.futures import ThreadPoolExecutor

import numpy as np
from caveclient import CAVEclient

from pipeline import run_cell

client = CAVEclient("minnie65_public", version=1926)    # pinned version (L05)
skeletons = client.skeleton                              # build the sub-client once, before any threads


def fetch_micro(rid):
    return skeletons.get_skeleton(rid, output_format="dict")


def pick_cells(n):                                       # L06's two table checks
    proof = client.materialize.query_table("proofreading_status_and_strategy")
    nuc = client.materialize.query_table("nucleus_detection_v0")
    roots = nuc["pt_root_id"].to_numpy()
    ids, counts = np.unique(roots[roots != 0], return_counts=True)
    n_nuc = dict(zip(ids, counts))
    clean = proof[proof["status_dendrite"] & proof["status_axon"]]
    good = [int(r) for r in clean["pt_root_id"].to_numpy() if n_nuc.get(r, 0) == 1]
    return good[:n]


if __name__ == "__main__":
    cells = pick_cells(8)
    t = time.perf_counter()
    with ThreadPoolExecutor(max_workers=4) as pool:
        futures = [pool.submit(run_cell, rid, fetch_micro) for rid in cells]
    for rid, f in zip(cells, futures):
        print(rid, f.result())
    print(f"{time.perf_counter() - t:.2f} s")