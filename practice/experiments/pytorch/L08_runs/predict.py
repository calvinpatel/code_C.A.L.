import torch
from torch import nn

ckpt = torch.load("best.pt")
print("from step", ckpt["step"], "  val loss", round(ckpt["val_loss"], 2))

net = nn.Sequential(nn.Linear(2, 64), nn.ReLU(), nn.Linear(64, 2))
net.load_state_dict(ckpt["net"])
net.eval()

new = torch.tensor([[150.0, 0.25]])                                  # one new vertex: path µm, radius µm
x_new = (new - ckpt["mean"]) / ckpt["sd"]

with torch.no_grad():
    probs = torch.softmax(net(x_new), dim=1)
print("axon, dendrite:", probs)