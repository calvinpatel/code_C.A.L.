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

best = float("inf")                                       # infinity, so the first loss always beats it
for step in range(2001):
    if step % 250 == 0:
        with torch.no_grad():
            val_loss = loss_fn(net(x_val), y_val).item()  # .item(): a plain number
        print(f"step {step:4d}   val loss {val_loss:.2f}")

        # YOUR LINES: if val_loss is a new low, update best and save a dictionary to "best.pt"
        # with these keys: "net", "mean", "sd", "step", "val_loss"
        if val_loss < best:
            best = val_loss
            torch.save({
                "net": net.state_dict(),
                "mean": mean,
                "sd": sd,
                "step": step,
                "val_loss": val_loss
            }, "best.pt")

    opt.zero_grad()
    loss = loss_fn(net(x_train), y_train)
    loss.backward()
    opt.step()