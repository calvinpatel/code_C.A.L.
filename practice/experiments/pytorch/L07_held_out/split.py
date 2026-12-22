import torch
from torch import nn

from small_cells import small_cells

# 4 invented cells, 120 vertices each: 60 axon, 60 dendrite
feats_np, labels_np, cell_np = small_cells()
feats = torch.from_numpy(feats_np).float()        # (480, 2): path µm, radius µm
labels = torch.from_numpy(labels_np)              # (480,): 0 axon, 1 dendrite
cell = torch.from_numpy(cell_np)                  # (480,): which cell each vertex belongs to


def fit_and_score(is_val, steps=2000):
    """Train on the rows where is_val is False, then score both groups."""
    x_train, y_train = feats[~is_val], labels[~is_val]          # ~ flips the mask: the rows NOT hidden
    x_val, y_val = feats[is_val], labels[is_val]
    mean, sd = x_train.mean(dim=0), x_train.std(dim=0)          # these two lines are core idea 2
    x_train, x_val = (x_train - mean) / sd, (x_val - mean) / sd

    torch.manual_seed(0)
    net = nn.Sequential(nn.Linear(2, 64), nn.ReLU(), nn.Linear(64, 2))
    loss_fn = nn.CrossEntropyLoss()
    opt = torch.optim.SGD(net.parameters(), lr=0.5)
    for step in range(steps):                                   # L05's loop, training rows only
        opt.zero_grad()
        loss = loss_fn(net(x_train), y_train)
        loss.backward()
        opt.step()

    with torch.no_grad():
        train_acc = (net(x_train).argmax(dim=1) == y_train).float().mean()
        val_acc = (net(x_val).argmax(dim=1) == y_val).float().mean()
    print(f"trained on {len(y_train)}, scored on {len(y_val)}   "
          f"train accuracy {train_acc:.2f}   val accuracy {val_acc:.2f}")


# split 1: 120 random vertices held out
torch.manual_seed(0)
random_rows = torch.randperm(480)[:120]           # the numbers 0 to 479 shuffled, first 120 kept
by_vertex = torch.zeros(480, dtype=torch.bool)    # all False
by_vertex[random_rows] = True
fit_and_score(by_vertex)

# split 2: all 120 vertices of cell 3 held out
by_cell = cell == 3
fit_and_score(by_cell)

for i in range(4):
    by_cell = cell == i
    print(f"cell {i} held out")
    fit_and_score(by_cell)