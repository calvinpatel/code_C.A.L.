from scipy import ndimage

from scope import take_picture

img, truth = take_picture()


def dice_of(mask):
    """Dice of a mask against truth: 0 = no overlap, 1 = identical."""
    return 2 * (mask & truth).sum() / (mask.sum() + truth.sum())


for sigma in (0.5, 0.8, 1, 2, 3):
    for cut in range(80, 121, 10):
        smooth = ndimage.gaussian_filter(img.astype(float), sigma)   # blur, sigma in pixels
        mask = smooth > cut
        print(f"cut {cut}, sigma {sigma}: dice {dice_of(mask):.3f}, wrong pixels {(mask != truth).sum()}")