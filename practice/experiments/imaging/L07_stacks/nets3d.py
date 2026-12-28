import torch
from torch import nn


def conv(c_in, c_out):
    return nn.Sequential(nn.Conv3d(c_in, c_out, 3, padding=1), nn.BatchNorm3d(c_out) ,nn.ReLU())


class UNet(nn.Module):
    def __init__(self):
        super().__init__()
        self.shrink = nn.MaxPool3d(2)
        self.grow = nn.Upsample(scale_factor=2)
        self.down1 = conv(1, 8)
        self.down2 = conv(8, 16)
        self.down3 = conv(16, 32)
        self.bottom = conv(32, 64)
        self.up3 = conv(64 + 32, 32)
        self.up2 = conv(32 + 16, 16)
        self.up1 = conv(16 + 8, 8)
        self.out = nn.Conv3d(8, 1, 3, padding=1)

    def forward(self, x):
        d1 = self.down1(x)                                  # (N, 8, 64, 64)
        d2 = self.down2(self.shrink(d1))                    # (N, 16, 32, 32)
        d3 = self.down3(self.shrink(d2))                    # (N, 32, 16, 16)
        b = self.bottom(self.shrink(d3))                    # (N, 64, 8, 8)

        u3 = self.up3(torch.cat([self.grow(b), d3], dim=1))
        u2 = self.up2(torch.cat([self.grow(u3), d2], dim=1))
        u1 = self.up1(torch.cat([self.grow(u2), d1], dim=1))
        return self.out(u1)


if __name__ == "__main__":
    print(UNet()(torch.zeros(2, 1, 16, 64, 64)).shape)    # a fake batch, only to check the shape