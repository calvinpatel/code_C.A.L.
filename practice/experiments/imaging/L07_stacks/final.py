import numpy as np
import torch
from scipy import ndimage

from nets import UNet
from scope import hand_trace, take_picture
from tiles import predict_tiles
from tracing import clean, trace, trace_score

ckpt = torch.load("unet.pt")
net = UNet()
net.load_state_dict(ckpt["net"])
net.eval()

total = np.zeros(5)
for n in range(20, 26):                                          # the six test neurons
    img, truth = take_picture(n)
    hand = hand_trace(n)                                         # the right answer: a point every 0.1 µm
    length = round(len(hand) * 0.1)                              # the hand trace's length in µm

    # tracer 1: the blur
    smooth = ndimage.gaussian_filter(img.astype(float), 1.5)
    blur_mask = clean(smooth > 58)                               # steps 1 and 2
    blur_swc = trace(blur_mask)                                  # step 3
    blur_missed, blur_extra = trace_score(blur_swc, hand)        # step 4

    # tracer 2: your network
    x = (torch.from_numpy(img).float()[None, None] - ckpt["mean"]) / ckpt["sd"]
    logits = predict_tiles(net, x, margin=32)                    # (512, 512), one logit per pixel
    # your turn: net_mask, then net_swc, then net_missed and net_extra
    net_mask = clean((logits > 0).numpy())
    net_swc = trace(net_mask)
    net_missed, net_extra = trace_score(net_swc, hand)

    print(n, "length", length, "| blur", blur_missed, blur_extra, "| network", net_missed, net_extra)
    total += [length, blur_missed, blur_extra, net_missed, net_extra]

print("total", total)