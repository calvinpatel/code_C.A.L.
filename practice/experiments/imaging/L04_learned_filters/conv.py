import torch
from torch import nn

from scope import take_picture

img, truth = take_picture()                          # (64, 64) each, same picture as L01-L03
x = torch.from_numpy(img).float()[None, None]        # (64, 64) -> (1, 1, 64, 64)
print(x.shape)

conv = nn.Conv2d(1, 1, 3, padding=1, bias=False)     # one 3 x 3 kernel, no bias (L01 had none)
print(conv.weight.shape)

with torch.no_grad():
    conv.weight[:] = 1 / 9                           # put L01's kernel in by hand

out = conv(x)
print(out.shape)
print(round(out[0, 0, 9, 19].item(), 1))             # L01's smooth[9, 19] was 132.4

x_std = (x - x.mean()) / x.std()
y = torch.from_numpy(truth).float()[None, None]

learner = nn.Conv2d(1, 1, 3, padding=1)

loss_fn = nn.MSELoss()
opt = torch.optim.SGD(learner.parameters(), lr=0.1)

for step in range(300):
    opt.zero_grad()
    pred = learner(x_std)
    loss = loss_fn(pred, y)
    loss.backward()
    opt.step()

print(loss.item(), learner.weight)



torch.manual_seed(0)

net = nn.Sequential(
    nn.Conv2d(1, 8, 3, padding=1),
    nn.ReLU(),
    nn.Conv2d(8, 1, 3, padding=1),
)
loss_fn = nn.MSELoss()
opt = torch.optim.SGD(net.parameters(), lr=0.1)

for step in range(300):
    opt.zero_grad()
    pred = net(x_std)
    loss = loss_fn(pred, y)
    loss.backward()
    opt.step()

wrong = ((pred[0, 0] > 0.5).numpy() != truth).sum()  # pixels where our mask and truth disagree
print(net[2].weight.shape)                           # net[2] is the second conv layer
print(loss.item(), wrong)