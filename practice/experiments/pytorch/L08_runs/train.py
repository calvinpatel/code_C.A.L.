import json
import time
from datetime import datetime

import torch
from torch import nn
from torch.utils.data import DataLoader, TensorDataset

from cells import PATHS, load_cells

settings = {"seed": 0, "hidden": 8, "lr": 0.1, "batch_size": 256, "epochs": 10,
            "device": "mps"}                                   # 1. YOUR CHOICE for this network: "cpu" or "mps"
device = settings["device"]
torch.manual_seed(settings["seed"])                       # before anything random happens

# split by cell: 6 real cells train, 2 are held out, one ruler for both
f_train, l_train = load_cells(PATHS[:6])
f_val, l_val = load_cells(PATHS[6:])
feats_train, y_train = torch.from_numpy(f_train).float(), torch.from_numpy(l_train)
feats_val, y_val = torch.from_numpy(f_val).float(), torch.from_numpy(l_val)
mean, sd = feats_train.mean(dim=0), feats_train.std(dim=0)
x_train = (feats_train - mean) / sd
x_val = (feats_val - mean) / sd

loader = DataLoader(TensorDataset(x_train, y_train), batch_size=settings["batch_size"], shuffle=True)
net = nn.Sequential(nn.Linear(2, settings["hidden"]), nn.ReLU(), nn.Linear(settings["hidden"], 2))
# 2. YOUR LINES: put net, x_val and y_val on device
net.to(device)
x_val = x_val.to(device)
y_val = y_val.to(device)

loss_fn = nn.CrossEntropyLoss()
opt = torch.optim.SGD(net.parameters(), lr=settings["lr"])

best = float("inf")
start = time.perf_counter()
for epoch in range(1, settings["epochs"] + 1):
    for xb, yb in loader:
        # 3. YOUR LINES: put this batch on device
        xb = xb.to(device)
        yb = yb.to(device)
        opt.zero_grad()
        loss = loss_fn(net(xb), yb)
        loss.backward()
        opt.step()

    with torch.no_grad():
        val_logits = net(x_val)
        val_loss = loss_fn(val_logits, y_val).item()
        val_acc = (val_logits.argmax(dim=1) == y_val).float().mean().item()
    print(f"epoch {epoch:2d}   val loss {val_loss:.4f}   val accuracy {val_acc:.3f}")

    # 4. YOUR LINES: on a new low, update best, set best_epoch and best_acc,
    #    and save a dictionary to "best_cells.pt" with the keys "net", "mean", "sd", "settings"
    if val_loss < best:
        best = val_loss
        best_epoch = epoch
        best_acc = val_acc
        torch.save({
            "net": net.state_dict(),
            "mean": mean,
            "sd": sd,
            "settings": settings,
        }, "best_cells.pt")

seconds = time.perf_counter() - start

record = {"ran_at": datetime.now().isoformat(), **settings,
          "best_epoch": best_epoch, "best_val_loss": best, "val_acc": best_acc, "seconds": seconds}
# 5. YOUR LINES: add record as one line to "cell_runs.jsonl"
with open("cell_runs.jsonl", "a") as f:
    f.write(json.dumps(record) + "\n")
