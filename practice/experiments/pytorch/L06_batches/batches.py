import torch
from torch.utils.data import Dataset, DataLoader

# --- Core idea 1: a Dataset ---

torch.set_printoptions(sci_mode=False)    # print 300.0000, not 3.0000e+02

# invented for today: 10 vertices of one cell
# column 0 = path from the soma (µm), column 1 = radius (µm)
feats = torch.tensor([[ 40.0, 0.80],
                      [120.0, 0.30],
                      [200.0, 0.20],
                      [300.0, 0.15],
                      [420.0, 0.12],
                      [ 30.0, 0.90],
                      [ 60.0, 0.70],
                      [ 90.0, 0.55],
                      [130.0, 0.40],
                      [170.0, 0.30]])
labels = torch.tensor([0, 0, 0, 0, 0, 1, 1, 1, 1, 1])    # slot 0 = axon, slot 1 = dendrite


class VertexDataset(Dataset):
    def __init__(self, feats, labels):    # runs once, when the dataset is built
        self.feats = feats
        self.labels = labels

    def __len__(self):                    # runs on len(ds)
        return len(self.labels)

    def __getitem__(self, i):             # runs on ds[i]
        return self.feats[i], self.labels[i]


ds = VertexDataset(feats, labels)
print(len(ds))
print(ds[3])

count = 0
for i in range(len(ds)):
    x, y = ds[i]
    if y == 1:
        count += 1
print(count)


# --- Core idea 2: a DataLoader ---

torch.manual_seed(0)                      # pins the shuffle, so your order should match mine
loader = DataLoader(ds, batch_size=3, shuffle=True)

print(len(loader))                        # batches per epoch
for epoch in range(1, 3):
    print("epoch", epoch)
    for xb, yb in loader:                 # one batch per turn
        # shapes of xb and yb, then the batch's paths (column 0) and its labels
        print("  ", len(xb), (yb == 1).sum().item())


# --- Core idea 3: the loop with batches inside ---









