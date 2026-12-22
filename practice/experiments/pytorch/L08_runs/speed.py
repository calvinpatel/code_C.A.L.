import time

import torch
from torch import nn


def ms_per_step(device, hidden, rows, steps=50):
    """Average milliseconds for one training step on this device."""
    net = nn.Sequential(nn.Linear(2, hidden), nn.ReLU(),
                        nn.Linear(hidden, hidden), nn.ReLU(), nn.Linear(hidden, 2))
    xb = torch.rand(rows, 2)                    # invented vertices: path, radius
    yb = torch.randint(0, 2, (rows,))           # invented labels, 0 or 1

    # YOUR LINES: put the network, the batch and the labels on device
    net.to(device)
    xb = xb.to(device)
    yb = yb.to(device)

    loss_fn = nn.CrossEntropyLoss()
    opt = torch.optim.SGD(net.parameters(), lr=0.01)
    for step in range(steps + 5):
        if step == 5:                           # the first 5 steps are a warm-up, not timed
            loss.item()
            start = time.perf_counter()         # a precise clock, in seconds
        opt.zero_grad()
        loss = loss_fn(net(xb), yb)
        loss.backward()
        opt.step()
    loss.item()                                 # wait until the device has finished its work
    return (time.perf_counter() - start) * 1000 / steps


for hidden, rows in [(8, 256), (2048, 4096)]:
    for device in ["cpu", "mps"]:
        ms = ms_per_step(device, hidden, rows)
        print(f"hidden {hidden:4d}   batch {rows:4d}   {device}   {ms:8.2f} ms per step")