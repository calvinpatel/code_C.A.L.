import numpy as np
from intern import array
from cloudvolume import CloudVolume

BOSS_URI = "bossdb://microns/minnie65_8x8x40/em"       # collection/experiment/channel

if __name__ == "__main__":
    bd = array(BOSS_URI)                               # open: metadata only
    bd._channel.cloudvolume.parallel = 1               # workaround: download in this process
    print(bd.shape)                                    # z, y, x
    patch = bd[21360, 103936:104000, 120320:120400]    # z, y, x, global voxels
    print(patch.shape, patch.dtype)

    em_cv = CloudVolume("precomputed://https://bossdb-open-data.s3.amazonaws.com/iarpa_microns/minnie/minnie65/em", progress=False)
    em_cut = em_cv[120192:120448, 103808:104064, 21360]

    bd_cut = bd[21360, 103808:104064, 120192:120448]

    print(np.array_equal(em_cut[:, :, 0, 0].T, bd_cut))