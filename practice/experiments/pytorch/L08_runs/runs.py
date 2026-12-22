import json
from datetime import datetime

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
loss_fn = nn.CrossEntropyLoss()


def run(hidden, seed):
    """Train one network from scratch and return its lowest validation loss."""
    torch.manual_seed(seed)
    net = nn.Sequential(nn.Linear(2, hidden), nn.ReLU(), nn.Linear(hidden, 2))
    opt = torch.optim.SGD(net.parameters(), lr=0.5)
    best = float("inf")
    for step in range(2001):
        if step % 50 == 0:
            with torch.no_grad():
                best = min(best, loss_fn(net(x_val), y_val).item())
        opt.zero_grad()
        loss = loss_fn(net(x_train), y_train)
        loss.backward()
        opt.step()
    return best


for hidden in [8, 64]:
    for seed in range(5):
        best = run(hidden, seed)
        print(f"hidden {hidden:2d}   seed {seed}   best val loss {best:.2f}")

        # YOUR LINES: build a dictionary called record with the keys
        # "ran_at" (datetime.now().isoformat()), "hidden", "seed" and "best_val_loss",
        # then add it as one line to "runs.jsonl"
        record = {
            "ran_at": datetime.now().isoformat(),
            "hidden": hidden,
            "seed": seed,
            "best_val_loss": best
        }
        with open("runs.jsonl", "a") as f:
            f.write(json.dumps(record) + "\n")