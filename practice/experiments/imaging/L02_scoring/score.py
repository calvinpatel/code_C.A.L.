from scope import take_picture

img, truth = take_picture()      # the picture, and the pixels that really are neuron
mask = img > 120

hits = (mask & truth).sum()              # called neuron, and really neuron
precision = hits / mask.sum()            # of the pixels we called neuron
recall = hits / truth.sum()              # of the pixels that really are neuron
dice = 2 * hits / (mask.sum() + truth.sum())
accuracy = (mask == truth).mean()        # of all 4,096 pixels

print("hits", hits, "called neuron", mask.sum(), "really neuron", truth.sum())
print(f"accuracy {accuracy:.3f}")
print(f"precision {precision:.3f}  recall {recall:.3f}  dice {dice:.3f}")

for cut in range(80, 161, 20):
    mask = img > cut
    hits = (mask & truth).sum()
    precision = hits / mask.sum()
    recall = hits / truth.sum()
    dice = 2 * hits / (mask.sum() + truth.sum())
    print(f"cut {cut}: precision {precision:.3f}  recall {recall:.3f}  dice {dice:.3f}")