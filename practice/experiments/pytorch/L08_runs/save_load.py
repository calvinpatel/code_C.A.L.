import torch
from torch import nn


def make_net():
    return nn.Sequential(nn.Linear(2, 8), nn.ReLU(), nn.Linear(8, 2))


torch.manual_seed(0)
net = make_net()
for name, values in net.state_dict().items():      # a dictionary: name -> tensor
    print(name, tuple(values.shape))

torch.save(net.state_dict(), "demo.pt")            # write it to a file

fresh = make_net()                                 # same layers, its own random weights
vertex = torch.tensor([[0.5, -1.0]])               # one invented vertex, already standardised
with torch.no_grad():
    print("net            ", net(vertex))
    print("fresh, before  ", fresh(vertex))
    fresh.load_state_dict(torch.load("demo.pt"))   # copy the saved weights into fresh
    print("fresh, after   ", fresh(vertex))