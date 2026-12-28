import numpy as np
import torch
from torch import nn
from torch.utils.data import DataLoader

from patches import PatchDataset
from scope import take_picture, score
from nets import UNet

imgs = np.stack([take_picture(n)[0] for n in range(16)])        # the 16 training pictures
mean, sd = imgs.mean(), imgs.std()                              # from the training neurons only
loader = DataLoader(PatchDataset(range(16), mean, sd), batch_size=16, shuffle=True)

held_out = [take_picture(n) for n in range(16, 20)]             # 4 whole neurons, never trained on
x_val = torch.stack([torch.from_numpy(img).float() for img, _ in held_out])[:, None]
x_val = (x_val - mean) / sd                                     # (4, 1, 512, 512)
truth_val = np.stack([truth for _, truth in held_out])          # (4, 512, 512)

torch.manual_seed(0)
net = UNet()
loss_fn = nn.BCEWithLogitsLoss()
opt = torch.optim.SGD(net.parameters(), lr=0.1)

y_val = torch.from_numpy(truth_val).float()[:, None]            # (4, 1, 512, 512)

best = float("inf")                                             # the lowest validation loss so far
for epoch in range(10):
    net.train()
    for xb, yb in loader:                                       # (16, 1, 64, 64) each
        opt.zero_grad()
        loss = loss_fn(net(xb), yb)
        loss.backward()
        opt.step()

    net.eval()
    with torch.no_grad():
        logits = net(x_val)
    val_loss = loss_fn(logits, y_val).item()
    mask = (logits[:, 0] > 0).numpy()
    accuracy = (mask == truth_val).mean()
    if val_loss < best:
        best = val_loss
        torch.save({"net": net.state_dict(), "mean": float(mean), "sd": float(sd)}, "unet.pt")
    print(epoch + 1, round(val_loss, 3), round(float(accuracy), 3), score(mask, truth_val))