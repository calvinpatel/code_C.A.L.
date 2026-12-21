import torch
from torch import nn
from torch.utils.data import Dataset, DataLoader

from cells import PATHS, load_cells


class VertexDataset(Dataset):                     # the same class as in batches.py
    def __init__(self, feats, labels):
        self.feats = feats
        self.labels = labels

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, i):
        return self.feats[i], self.labels[i]


# the table: every axon and dendrite vertex of the 8 real cells
feats_np, labels_np = load_cells(PATHS)
feats = torch.from_numpy(feats_np).float()        # (N, 2): path µm, radius µm
labels = torch.from_numpy(labels_np)              # (N,): 0 axon, 1 dendrite

mean = feats.mean(dim=0)
sd = feats.std(dim=0)
x = (feats - mean) / sd                           # standardised, as in L04

ds = VertexDataset(x, labels)
loader = DataLoader(ds, batch_size=256, shuffle=True)

torch.manual_seed(0)
net = nn.Sequential(nn.Linear(2, 8), nn.ReLU(), nn.Linear(8, 2))
loss_fn = nn.CrossEntropyLoss()
opt = torch.optim.SGD(net.parameters(), lr=0.1)


def report(tag):
    """Loss and accuracy on the whole table, with nothing recorded."""
    with torch.no_grad():
        logits = net(x)
        loss = loss_fn(logits, labels)
        acc = (logits.argmax(dim=1) == labels).float().mean()
    print(f"{tag}  loss {loss.item():.4f}  accuracy {acc.item():.3f}")


print(len(ds), "vertices,", len(loader), "batches per epoch")
report("start  ")
steps = 0
for epoch in range(1, 6):
    for xb, yb in loader:                         # one batch per turn
        opt.zero_grad()
        logits = net(xb)                          # only this batch's rows
        loss = loss_fn(logits, yb)
        loss.backward()
        opt.step()                                # the weights move once per batch
        steps += 1
    report(f"epoch {epoch}")
print(steps, "steps")



