import torch

from nets import UNet
from scope import take_picture


def predict_tiles(net, x, size=64, margin=0):
    """x: (1, 1, H, W), standardised. Predicts it in tiles and returns (H, W) logits."""
    H, W = x.shape[2:]
    out = torch.zeros(H, W)
    for r in range(0, H, size):                                 # r, c: the top-left corner of this tile's own pixels
        for c in range(0, W, size):
            r0, c0 = max(r - margin, 0), max(c - margin, 0)     # start a margin early, but never before 0
            r1, c1 = r + size + margin, c + size + margin       # end a margin late
            with torch.no_grad():
                logits = net(x[:, :, r0:r1, c0:c1])[0, 0]       # the tile's answer, margin included
            # your turn: put this tile's own size x size pixels into the right place in out
            out[r:r + size, c:c + size] = logits[r - r0: r - r0 + size, c - c0: c - c0 + size]
    return out


if __name__ == "__main__":
    ckpt = torch.load("unet.pt")
    net = UNet()
    net.load_state_dict(ckpt["net"])
    net.eval()

    img, truth = take_picture(16)
    x = (torch.from_numpy(img).float()[None, None] - ckpt["mean"]) / ckpt["sd"]
    with torch.no_grad():
        whole = net(x)[0, 0] > 0                                # one pass over the whole picture

    for margin in (0, 8, 16, 24, 32):
        tiled = predict_tiles(net, x, margin=margin) > 0
        print(margin, (tiled != whole).sum().item())            # pixels that differ from the one-pass mask