import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from cells import PATHS, load_cells

# split by cell: 6 real cells train, 2 are held out
f_train, l_train = load_cells(PATHS[:6])
f_val, l_val = load_cells(PATHS[6:])
feats_train, y_train = torch.from_numpy(f_train).float(), torch.from_numpy(l_train)
feats_val, y_val = torch.from_numpy(f_val).float(), torch.from_numpy(l_val)

# one ruler for both groups
mean = feats_train.mean(dim=0)
sd = feats_train.std(dim=0)
x_train = (feats_train - mean) / sd
x_val = (feats_val - mean) / sd

loader = DataLoader(TensorDataset(x_train, y_train), batch_size=256, shuffle=True)

torch.manual_seed(0)
net = nn.Sequential(nn.Linear(2, 8), nn.ReLU(), nn.Linear(8, 2))
loss_fn = nn.CrossEntropyLoss()
opt = torch.optim.SGD(net.parameters(), lr=0.1)

for epoch in range(1, 11):
    for xb, yb in loader:
        opt.zero_grad()
        loss = loss_fn(net(xb), yb)
        loss.backward()
        opt.step()

    with torch.no_grad():
        train_loss = loss_fn(net(x_train), y_train)
        val_loss = loss_fn(net(x_val), y_val)
        val_acc = (net(x_val).argmax(dim=1) == y_val).float().mean()

    print(f"epoch {epoch:2d}   train loss {train_loss:.4f}   val loss {val_loss:.4f}   val accuracy {val_acc:.3f}")