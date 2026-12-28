import numpy as np
from scipy import ndimage

row = np.full(12, 90.0)                              # invented: 12 pixels along one bright branch
kernel = np.full(3, 1 / 3)                           # L01's averaging kernel, in one direction


def blur(piece):
    return ndimage.correlate(piece, kernel, mode="constant")    # zeros past the ends, like padding=1


print("whole:   ", blur(row))

left = blur(row[0:6])                                # two tiles, side by side
right = blur(row[6:12])
print("no margin:", np.concatenate([left, right]))

r, size, margin = 6, 6, 1                            # the right tile again, now with a margin
r0 = r - margin                                      # 5: start one pixel early
right = blur(row[r0:r + size])                       # 7 pixels go in and 7 come out
print("right:   ", right)
right = right[r - r0:r - r0 + size]                  # [1:7]: keep its own 6, drop the margin
left = blur(row[0:7])[0:6]                           # the left tile ends one pixel late
print("margin 1:", np.concatenate([left, right]))