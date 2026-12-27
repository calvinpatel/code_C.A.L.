import torch
from torch import nn

pic = torch.tensor([[0., 9., 0., 0.],                 # invented: a branch one pixel wide,
                    [1., 8., 0., 1.],                 # in column 1
                    [0., 9., 1., 0.],
                    [0., 7., 0., 2.]])[None, None]    # (1, 1, 4, 4)

shrink = nn.MaxPool2d(2)                              # keeps the biggest of each 2 x 2 block
grow = nn.Upsample(scale_factor=2)                    # copies each number into a 2 x 2 block

small = shrink(pic)
print(small)
print(grow(small))