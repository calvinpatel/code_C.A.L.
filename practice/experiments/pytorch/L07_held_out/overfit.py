import torch
from torch import nn

from small_cells import small_cells

feats_np, labels_np, cell_np = small_cells()
feats = torch.from_numpy(feats_np).float()
labels = torch.from_numpy(labels_np)
is_val = torch.from_numpy(cell_np) == 3                   # cell 3 held out

y_train, y_val = labels[~is_val], labels[is_val]
mean, sd = feats[~is_val].mean(dim=0), feats[~is_val].std(dim=0)
x_train = (feats[~is_val] - mean) / sd
x_val = (feats[is_val] - mean) / sd

torch.manual_seed(0)
net = nn.Sequential(nn.Linear(2, 64), nn.ReLU(), nn.Linear(64, 2))
loss_fn = nn.CrossEntropyLoss()
opt = torch.optim.SGD(net.parameters(), lr=0.5)

for step in range(2001):
    if step % 250 == 0:                                   # measure: no backward, no step
        with torch.no_grad():
            train_loss = loss_fn(net(x_train), y_train)
            val_logits = net(x_val)
            val_loss = loss_fn(val_logits, y_val)
            val_acc = (val_logits.argmax(dim=1) == y_val).float().mean()
        print(f"step {step:4d}   train loss {train_loss:.2f}   val loss {val_loss:.2f}   val accuracy {val_acc:.2f}")

    opt.zero_grad()                                       # train: the training cells only
    loss = loss_fn(net(x_train), y_train)
    loss.backward()
    opt.step()