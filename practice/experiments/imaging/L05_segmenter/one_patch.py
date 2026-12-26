import torch
from torch import nn

from scope import take_picture, score

img, truth = take_picture(3)                            # neuron 3
img_patch = img[300:364, 150:214]                       # one 64 x 64 patch of it
truth_patch = truth[300:364, 150:214]                   # the same patch of the answer

x = torch.from_numpy(img_patch).float()[None, None]     # (1, 1, 64, 64), as in L04
y = torch.from_numpy(truth_patch).float()[None, None]   # 1.0 = neuron, 0.0 = background
mean, sd = x.mean(), x.std()
x_std = (x - mean) / sd

torch.manual_seed(0)
net = nn.Sequential(
    nn.Conv2d(1, 8, 3, padding=1), nn.ReLU(),
    nn.Conv2d(8, 8, 3, padding=1), nn.ReLU(),
    nn.Conv2d(8, 8, 3, padding=1), nn.ReLU(),
    nn.Conv2d(8, 1, 3, padding=1),
)

loss_fn = nn.BCEWithLogitsLoss()
opt = torch.optim.SGD(net.parameters(), lr=0.1)

print(loss_fn(net(x_std), y).item())  # before training
for step in range(2000):
    opt.zero_grad()
    pred = net(x_std)
    loss = loss_fn(pred, y)
    loss.backward()
    opt.step()

print(loss.item())

mask = (torch.sigmoid(pred[0, 0]) > 0.5).numpy()
print(score(mask, truth_patch))


print("neurons it never saw:")
for n in range(16, 20):
    img_new, truth_new = take_picture(n)                       # a whole (512, 512) picture
    x_new = torch.from_numpy(img_new).float()[None, None]
    with torch.no_grad():
        logits = net((x_new - mean) / sd)                      # same mean and SD as in training
    print(n, score((logits[0, 0] > 0).numpy(), truth_new))