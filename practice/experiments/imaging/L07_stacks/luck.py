import numpy as np

rng = np.random.default_rng(0)

# invented: 20 "networks" that only guess, each scored on 50 pixels. 1 = right, 0 = wrong
val = rng.integers(0, 2, (20, 50)).mean(axis=1)      # (20,): each network's share right on validation
test = rng.integers(0, 2, (20, 50)).mean(axis=1)     # the same 20, on pixels we never chose with

best = val.argmax()                                  # pick the winner
print("winner on validation:", val[best])
print("winner on test:      ", test[best])