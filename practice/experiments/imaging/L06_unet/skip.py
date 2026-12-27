import torch
from torch import nn

shrink = nn.MaxPool2d(2)
grow = nn.Upsample(scale_factor=2)

pic = torch.tensor([[0., 9., 0., 0.],                 # the same picture as in shrink.py
                    [1., 8., 0., 1.],
                    [0., 9., 1., 0.],
                    [0., 7., 0., 2.]])[None, None]    # (1, 1, 4, 4)

wide = grow(shrink(pic))                              # (1, 1, 4, 4), blocky
both = torch.cat([wide, pic], dim=1)                  # lay them side by side as channels

print(both.shape)
print(both[0, :, 0, 0])                               # both channels at row 0, column 0
print(both[0, :, 0, 1])                               # both channels at row 0, column 1