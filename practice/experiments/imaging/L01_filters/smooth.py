import matplotlib.pyplot as plt
import numpy as np
from scipy import ndimage             # SciPy's image tools

from scope import take_picture

img, truth = take_picture()

kernel = np.full((3, 3), 1 / 9)                         # nine equal weights that add up to 1
smooth = ndimage.correlate(img.astype(float), kernel)   # slide it over every pixel

patch = img[8:11, 18:21]                                # the 9 readings around pixel [9, 19]
print(patch)
print("by hand:", (patch * kernel).sum())
print("smooth[9, 19]:", smooth[9, 19])

fig, axs = plt.subplots(1, 2, figsize=(9, 4))
axs[0].imshow(img, cmap="gray", vmin=0, vmax=255)
axs[1].imshow(smooth, cmap="gray", vmin=0, vmax=255)
plt.show()


for cut in range(20, 201, 20):
    mask = smooth > cut
    specks = (mask & ~truth).sum()
    holes = (~mask & truth).sum()
    print("cut", cut, "specks", specks, "holes", holes, "total", specks + holes)