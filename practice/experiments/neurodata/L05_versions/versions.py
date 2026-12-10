import numpy as np
import pandas as pd
from caveclient import CAVEclient

nuc = pd.DataFrame({                      # dict: column name → that column's values
    "id":         [300101, 300102, 300103, 300104, 300105],
    "pt_root_id": [864691135000000201, 864691135000000202, 0,
                   864691135000000204, 864691135000000205],
    "volume":     [262.4, 301.9, 41.3, 288.0, 35.6],
})
print(nuc)

on_cell = nuc["pt_root_id"] != 0          # a column, by name → a mask, one bool per row
print(nuc[on_cell])                       # rows where the mask is True

ids = nuc[on_cell]["pt_root_id"].to_numpy()
print(ids, ids.dtype)

vol = nuc[nuc["volume"] > 100]["id"].to_numpy()
print(vol, vol.dtype)


# --------------------------------------------------------------------------
print("\n --- Core idea 1: A root id names a cell as it is right now ---")

client = CAVEclient("minnie65_public")
cell = 864691135572530981                                  # L04's tutorial cell

print(client.chunkedgraph.is_latest_roots([cell]))         # one bool per id: still current?
print(client.chunkedgraph.get_root_timestamps([cell]))     # when this id was created

past = client.chunkedgraph.get_past_ids([cell])["past_id_map"][cell]
print(len(past), past[:3])                                 # ids its pieces had before proofreading
print(client.chunkedgraph.get_latest_roots(past[0]))       # follow one of them forward to today

check = np.array(past[:5] + [cell])
print(client.chunkedgraph.is_latest_roots(check))
print(check[~client.chunkedgraph.is_latest_roots(check)])


# --------------------------------------------------------------------------
print("\n --- Core idea 2: A version is a dated snapshot ---")

versions = client.materialize.get_versions()
print(versions)                                      # every version you can pin
old, new = min(versions), max(versions)
print(client.materialize.get_timestamp(old))         # the moment each one froze
print(client.materialize.get_timestamp(new))

c_old = CAVEclient("minnie65_public", version=old)   # every query through c_old answers "as of old"
c_new = CAVEclient("minnie65_public", version=new)

row = c_new.materialize.query_table("nucleus_detection_v0",
                                    filter_equal_dict={"pt_root_id": cell})
print(row[["id", "pt_root_id"]])                     # a list of names → just those columns
nucleus = int(row["id"].to_numpy()[0])               # our cell's nucleus id, as a plain int

def root_at(c, nucleus):
    row = c.materialize.query_table("nucleus_detection_v0",
                                    filter_equal_dict={"id": nucleus})
    return int(row["pt_root_id"].to_numpy()[0])       # the root id of that nucleus, as a plain int

print(root_at(c_old, nucleus))
print(root_at(c_new, nucleus))








