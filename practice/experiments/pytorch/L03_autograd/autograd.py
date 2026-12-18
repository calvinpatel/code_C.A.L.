import torch

radius = torch.tensor([1.5, 1.4, 1.2, 1.0, 0.8, 0.7])  # µm, soma → tip (invented, from L02)

b = torch.tensor(0.5, requires_grad=True)   # record everything done to b
print(b)

loss = ((b - radius) ** 2).mean()           # the same MSE as L02
print(loss)

loss.backward()                             # walk the record back to b
print(b.grad)                               # slope of the loss at b = 0.5

b = torch.tensor(1.6, requires_grad=True)
print(b)

loss = ((b - radius) ** 2).mean()
print(loss)

loss.backward()
print(b.grad)

b = torch.tensor(1.1, requires_grad=True)
print(b)

loss = ((b - radius) ** 2).mean()
print(loss)

loss.backward()
print(b.grad)

# -----------------------------------------------------------------------------
print("\n --- Idea 2 · Two parameters, two slopes ---")

path = torch.tensor([0.0, 0.5, 1.0, 1.5, 2.0, 2.5])

w = torch.tensor(0.0, requires_grad=True)
b = torch.tensor(0.5, requires_grad=True)

pred = w * path + b
print(pred)

loss = ((pred - radius) ** 2).mean()
print(loss)

loss.backward()
print(w.grad, b.grad)


w = torch.tensor(0.0, requires_grad=True)
b = torch.tensor(1.1, requires_grad=True)

pred = w * path + b
print(pred)

loss = ((pred - radius) ** 2).mean()
print(loss)

loss.backward()
print(w.grad, b.grad)

# -----------------------------------------------------------------------------
print("\n --- Idea 3 · Stepping safely ---")

lr = 0.2
w = torch.tensor(0.0, requires_grad=True)
b = torch.tensor(0.5, requires_grad=True)
loss = ((w * path + b - radius) ** 2).mean()
loss.backward()

with torch.no_grad():
    w -= lr * w.grad
    b -= lr * b.grad
print(w, b)

w.grad.zero_()
b.grad.zero_()
print(w.grad, b.grad)


lr = 0.2
w = torch.tensor(0.0, requires_grad=True)
b = torch.tensor(0.5, requires_grad=True)

for step in range(1, 101):
    pred = w * path + b
    loss = ((pred - radius) ** 2).mean()
    loss.backward()

    with torch.no_grad():
        w -= lr * w.grad
        b -= lr * b.grad
    w.grad.zero_()
    b.grad.zero_()

    if step % 20 == 0:
        print(step, round(loss.item(), 4))  # .item(): one-number tensor → plain Python float

print(w, b)








