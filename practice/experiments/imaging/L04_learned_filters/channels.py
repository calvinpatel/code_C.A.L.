import torch
from torch import nn

bar = torch.zeros(5, 7)
bar[:, 2:5] = 100.0                                  # a bright branch, 3 pixels wide, on black
print(bar[2])                                        # the middle row

right_minus_left = torch.tensor([[-1.0, 0.0, 1.0],
                                 [-1.0, 0.0, 1.0],
                                 [-1.0, 0.0, 1.0]])
left_minus_right = torch.tensor([[1.0, 0.0, -1.0],
                                 [1.0, 0.0, -1.0],
                                 [1.0, 0.0, -1.0]])

layer = nn.Conv2d(1, 3, 3, padding=1, bias=False)    # three kernels in one layer
print(layer.weight.shape)

with torch.no_grad():
    layer.weight[0] = 1 / 9                          # kernel 0: is it bright around here?
    layer.weight[1] = right_minus_left               # kernel 1: is it brighter on the right?
    layer.weight[2] = left_minus_right               # kernel 2: is it brighter on the left?

out = layer(bar[None, None]).detach()                # detach: just the numbers, without autograd's record
print(out.shape)
print(out[0, 0, 2])                                  # channel 0, middle row
print(out[0, 1, 2])                                  # channel 1, middle row
print(torch.relu(out[0, 1, 2]))                      # channel 1 after ReLU
print(torch.relu(out[0, 2, 2]))                      # channel 2 after ReLU