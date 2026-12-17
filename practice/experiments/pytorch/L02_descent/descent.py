import torch

# Invented taper set: radius (µm) at 6 points along one dendrite, soma outward
radius = torch.tensor([1.5, 1.4, 1.2, 1.0, 0.8, 0.7])

backwards = torch.tensor([0.7, 0.8, 1.0, 1.2, 1.4, 1.5])  # tapers the wrong way
good = torch.tensor([1.4, 1.3, 1.2, 1.0, 0.8, 0.7])       # off by 0.1 at two points

print((backwards - radius).mean())   # average error, sign kept
print((good - radius).mean())

print(((backwards - radius) ** 2).mean())   # mean squared error
print(((good - radius) ** 2).mean())

# ---------------------------------------------------------------------------------
print("\n --- Core idea 1 · The loss ---")

def loss(b):
    return ((b - radius) ** 2).mean()

print(loss(0.6), loss(1.1), loss(1.6))


# ---------------------------------------------------------------------------------
print("\n --- Ground step · The slope at a point ---")

b = 1.6
for run in [0.5, 0.1, 0.01, 0.001]:
    rise = loss(b + run) - loss(b)
    print(run, rise, rise/run)

# ---------------------------------------------------------------------------------
print("\n --- Core idea 2 · Gradient descent ---")

def slope(b, run=0.001):              # rise over run, for a tiny run
    return (loss(b + run) - loss(b)) / run

b = 0.5
lr = 0.1
s = slope(b)
b = b - lr * s                        # step against the slope
print(s, b)

for step in range(1, 26):
    s = slope(b)
    b = b - lr * s
    if step % 5 == 0:
        print(step, b, loss(b))