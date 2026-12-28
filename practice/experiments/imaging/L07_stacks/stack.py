import numpy as np
import torch
from scipy import ndimage
from torch import nn

stack = np.zeros((5, 7, 7))                          # invented: 5 slices (z), 7 rows (y), 7 columns (x)
stack[1, 3, :] = 100                                 # a branch running across, in slice 1
stack[3, :, 3] = 100                                 # a branch running down, in slice 3

flat = stack.max(axis=0)                             # (7, 7): the brightest value along z at every spot
print("flat pieces:", ndimage.label(flat > 50)[1])
print("stack pieces:", ndimage.label(stack > 50)[1])

x = torch.from_numpy(stack).float()[None, None]      # (1, 1, 5, 7, 7)
layer = nn.Conv3d(1, 8, 3, padding=1)                # the same four inputs as nn.Conv2d
print("one kernel:", layer.weight.shape)
print("out:", layer(x).shape)