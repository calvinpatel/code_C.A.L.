import torch
from torch import nn

logits = torch.tensor([[ 3.0, -2.0],          # invented: the scores for a tiny 2 x 2 picture
                       [ 0.5,  1.0]])
y = torch.tensor([[1.0, 0.0],                 # invented truth: 1.0 = neuron, 0.0 = background
                  [1.0, 0.0]])

p = torch.sigmoid(logits)                     # each pixel's probability of being neuron
print(p)

p_true = torch.where(y == 1, p, 1 - p)        # neuron pixels take p, the others take 1 - p
print(-torch.log(p_true))                     # one loss per pixel (torch.log is ln)
print(-torch.log(p_true).mean())

loss_fn = nn.BCEWithLogitsLoss()              # all of the above in one call
print(loss_fn(logits, y))