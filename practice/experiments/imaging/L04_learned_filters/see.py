import torch
from torch import nn


def conv():
    """A 3 x 3 conv layer with every weight set to 1, so no answer cancels out."""
    layer = nn.Conv2d(1, 1, 3, padding=1, bias=False)
    with torch.no_grad():
        layer.weight[:] = 1.0
    return layer


def seen(net):
    """The slope of the middle output pixel for every pixel of the picture. 0 = it has no say."""
    pic = torch.ones(1, 1, 9, 9, requires_grad=True)     # the picture gets slopes this time
    net(pic)[0, 0, 4, 4].backward()                      # start from the middle output pixel
    return pic.grad[0, 0].int()


one = conv()
two = nn.Sequential(conv(), nn.ReLU(), conv())

print(seen(one))
print(seen(two))