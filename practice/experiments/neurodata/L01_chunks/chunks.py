from pathlib import Path

import numpy as np
import zarr
from zarr.storage import LocalStore

HERE = Path(__file__).parent

rng = np.random.default_rng(0)
em = rng.integers(0, 256, size=(64, 512, 512), dtype=np.uint8)

# print(em.shape)            # 64 sections, each 512 x 512
# print(em[10].shape)        # one section (z = 10): a y-x image
# print(em.dtype.itemsize)   # bytes per voxel
# print(em.size, em.nbytes)  # voxel count, total bytes


print("\nCore idea 1 — The chunk grid")
# an empty chunked array on disk, then fill it from em
vol = zarr.create_array(store=HERE / "vol.zarr", shape=em.shape, chunks=(16, 128, 128),
                        dtype="uint8", overwrite=True)
vol[:] = em                                    # writes every chunk to disk

files = sorted(p for p in (HERE / "vol.zarr" / "c").rglob("*") if p.is_file())
print(vol.chunks, vol.cdata_shape)
print(len(files))
print(files[0].relative_to(HERE), files[-1].relative_to(HERE))

z, y, x = 40, 300, 130
print(z // 16, y // 128, x // 128)

def chunk_file(z, y, x):
    return HERE / "vol.zarr" / "c" / str(z // 16) / str(y // 128) / str(x // 128)

print(chunk_file(16, 127, 128).exists())


print("\nCore idea 2 — The cost of a read")
reads = []  # every file key the store opens


class CountingStore(LocalStore):
    """A LocalStore that records each file it reads. Only a measuring tool."""
    async def get(self, key, *args, **kwargs):
        reads.append(key)
        return await super().get(key, *args, **kwargs)


vol = zarr.open_array(CountingStore(HERE / "vol.zarr"), mode="r")  # reopen, now counted

reads.clear()                         # forget the metadata reads from opening
section = vol[40]                     # one section
print(section.shape, len(reads), reads[0], reads[-1])

reads.clear()
column = vol[:, 300, 130]             # one voxel's column through all 64 sections
print(column.shape, len(reads), reads)

reads.clear()
box = vol[40:44, 300:364, 130:194]    # a small box inside one chunk
print(box.shape, len(reads), reads)

reads.clear()
a = vol[10:20, 120:130, 0:10]
print(a.shape, len(reads), reads)

reads.clear()
b = vol[:, 300, :]
print(b.shape, len(reads), reads)