import matplotlib.pyplot as plt

from scope import take_picture

img, truth = take_picture()       # the picture, and the pixels that really are neuron

cut = 100
mask = img > cut                  # True = "called neuron"

specks = (mask & ~truth).sum()    # called neuron, really background
holes = (~mask & truth).sum()     # called background, really neuron
print("neuron pixels:", truth.sum())
print("cut", cut, "specks", specks, "holes", holes)

fig, axs = plt.subplots(1, 3, figsize=(12, 4))
axs[0].imshow(img, cmap="gray", vmin=0, vmax=255)
axs[1].imshow(mask, cmap="gray")
axs[2].imshow(truth, cmap="gray")
plt.show()


for cut in range(20, 201, 20):
    mask = img > cut
    specks = (mask & ~truth).sum()
    holes = (~mask & truth).sum()
    print("cut", cut, "specks", specks, "holes", holes)