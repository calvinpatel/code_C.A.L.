import torch
from torch import nn

y = torch.zeros(100)                          # 100 invented pixels, all background...
y[:6] = 1.0                                   # ...except 6 neuron pixels

guess = torch.zeros(100)                      # logit 0 everywhere: p = 0.5
lazy = torch.full((100,), -2.75)              # logit -2.75 everywhere: p = 0.06

loss_fn = nn.BCEWithLogitsLoss()
print(loss_fn(guess, y), loss_fn(lazy, y))

loss_fn = nn.BCEWithLogitsLoss(pos_weight=torch.tensor(15.0))      # each neuron pixel counts 15 times
print(loss_fn(guess, y), loss_fn(lazy, y))