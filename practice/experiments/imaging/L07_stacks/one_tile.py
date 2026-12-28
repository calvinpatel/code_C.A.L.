import torch

from nets import UNet
from scope import take_picture

ckpt = torch.load("unet.pt")                         # your trained 2D network
net = UNet()
net.load_state_dict(ckpt["net"])
net.eval()

img, truth = take_picture(16)                        # one flat picture, (512, 512)
x = (torch.from_numpy(img).float()[None, None] - ckpt["mean"]) / ckpt["sd"]     # (1, 1, 512, 512)

out = torch.zeros(512, 512)                          # the empty answer sheet

tile = x[:, :, 48:144, 112:208]                      # own pixels plus 16 on every side
with torch.no_grad():
    logits = net(tile)[0, 0]                         # [0, 0]: first picture, its only channel
print("tile:  ", tile.shape)
print("logits:", logits.shape)

out[64:128, 128:192] = logits[16:80, 16:80]          # keep the middle, put it where it belongs
print("filled:", (out != 0).sum().item(), "of", out.numel())