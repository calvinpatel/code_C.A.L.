import torch
from torch import nn

# -------------------------------------------------------------------------------
print("\n --- Core idea 1 · nn.Linear: the model owns its numbers ---")

# invented taper set, same as L03
path = torch.tensor([0.0, 0.5, 1.0, 1.5, 2.0, 2.5])     # path from the soma, in 100 µm
radius = torch.tensor([1.5, 1.4, 1.2, 1.0, 0.8, 0.7])   # µm

x = path[:, None]            # (6,) -> (6, 1): six samples, one input each
line = nn.Linear(1, 1)       # creates its own weight and bias

print(line.weight)
print(line.bias)

# with torch.no_grad():
#     line.weight.fill_(-0.3)
#     line.bias.fill_(0.5)
#
# pred = line(x)
# print(pred)
# print(pred.shape)

with torch.no_grad():
    line.weight.fill_(0.0)
    line.bias.fill_(0.5)

print(line(x))

# -------------------------------------------------------------------------------
print("\n --- Core idea 1, second half · nn.Module: the box the layers live in ---")

class Taper(nn.Module):                  # a model is a subclass of nn.Module
    def __init__(self):
        super().__init__()               # nn.Module's own setup, first
        self.line = nn.Linear(1, 1)      # the layer this model owns

    def forward(self, x):                # how inputs become outputs
        return self.line(x)


model = Taper()
# with torch.no_grad():                    # yesterday's starting point
#     model.line.weight.fill_(0.0)
#     model.line.bias.fill_(0.5)
#
# pred = model(x)                          # runs forward(x) for you
# print(pred.shape)
#
# for name, p in model.named_parameters():     # each parameter with its name
#     print(name, tuple(p.shape), p.data)

# ----------------------------------------------------------------------------
print("\n --- Core idea 2 · The optimizer loop ---")

x = path[:, None]            # (6,) -> (6, 1): six samples, one input each
y = radius[:, None]
loss_fn = nn.MSELoss()
opt = torch.optim.SGD(model.parameters(), lr=0.2)

for step in range(1, 101):
    opt.zero_grad()
    pred = model(x)
    loss = loss_fn(pred, y)
    loss.backward()
    opt.step()

print(loss.item())
print(model.line.weight.data)
print(model.line.bias.data)

# -------------------------------------------------------------------------------
print("\n --- Core idea 3 · Standardising inputs ---")

path_um = torch.tensor([0.0, 50.0, 100.0, 150.0, 200.0, 250.0])   # same six points, in µm (invented)

mean = path_um.mean()                         # 125 µm
sd = path_um.std()                            # 93.54 µm
x_std = ((path_um - mean) / sd)[:, None]      # standardised, as a (6, 1) table

print(mean.item(), sd.item())
print(x_std[:, 0])

model_std = Taper()
with torch.no_grad():
    model_std.line.weight.fill_(0.0)
    model_std.line.bias.fill_(0.5)
opt_std = torch.optim.SGD(model_std.parameters(), lr=0.2)

for step in range(1, 26):
    opt_std.zero_grad()
    pred_std = model_std(x_std)
    loss_std = loss_fn(pred_std, y)
    loss_std.backward()
    opt_std.step()

print(loss_std.item())
print(model_std.line.weight.data)
print(model_std.line.bias.data)








