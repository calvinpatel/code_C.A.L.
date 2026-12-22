import torch
from torch import nn

device = "mps" if torch.backends.mps.is_available() else "cpu"   # pick it once
print("device:", device)

net = nn.Sequential(nn.Linear(2, 8), nn.ReLU(), nn.Linear(8, 2))
xb = torch.rand(256, 2)                # an invented batch of 256 vertices
print("before:  weights on", net[0].weight.device, "  batch on", xb.device)

net.to(device)                         # moves the network's own weights
xb = xb.to(device)                     # returns a moved copy, so keep it under the same name
print("after:   weights on", net[0].weight.device, "  batch on", xb.device)

print(net(xb).shape)