import numpy as np
from scipy import ndimage

from scope import take_picture

img, truth = take_picture()


def dice_of(mask):
    """Dice of a mask against truth: 0 = no overlap, 1 = identical."""
    return 2 * (mask & truth).sum() / (mask.sum() + truth.sum())


mask = ndimage.gaussian_filter(img.astype(float), 0.5) > 100   # light blur, specks survive

small = mask[23:29, 14:21]              # 6 x 7 corner: a bit of branch and two specks

labels, n = ndimage.label(small)        # number each connected piece; 0 = background
print(n)
print(labels)

sizes = np.bincount(labels.ravel())     # .ravel() lays the grid out flat; slot k = pixels in piece k
keep = sizes >= 3                       # one True / False per piece
keep[0] = False                         # slot 0 is the background, never a piece
print(sizes)
print(keep)

clean = keep[labels]                    # every pixel looks up its own piece's answer
print(clean.astype(int))


labels, n = ndimage.label(mask)
sizes = np.bincount(labels.ravel())
keep = sizes >= 20
keep[0] = False

print(n, sizes, dice_of(mask))

clean = keep[labels]

print(n, sizes, dice_of(clean))