import torch
from torch import nn

patch = torch.tensor([[[[2., 6.]]]])                  # invented: 1 patch, 1 channel, 2 pixels
dim_mate = torch.tensor([[[[2., 6.]]]])               # a second patch, just as dim
bright_mate = torch.tensor([[[[10., 14.]]]])          # a second patch, much brighter

batch1 = torch.cat([patch, dim_mate], dim=0)          # dim=0 is N: a batch of 2 patches
batch2 = torch.cat([patch, bright_mate], dim=0)

bn = nn.BatchNorm2d(1)                                # 1 channel

with torch.no_grad():
    print("training:", bn(batch1)[0], bn(batch2)[0])  # [0] picks out patch

    for _ in range(100):                              # pretend to train for a while
        bn(batch1)
        bn(batch2)
    print("stored mean:", bn.running_mean)

    bn.eval()
    print("predicting:", bn(batch1)[0], bn(batch2)[0])