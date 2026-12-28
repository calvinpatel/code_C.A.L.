import torch
from torch.utils.data import Dataset

from scope import take_picture

SIZE = 64


class PatchDataset(Dataset):
    """Random 64 x 64 patches, cut from a list of neurons."""

    def __init__(self, neurons, mean, sd):
        self.pictures = [take_picture(n) for n in neurons]      # one (img, truth) pair per neuron
        self.mean, self.sd = mean, sd

    def __len__(self):
        return 1600                                             # patches per epoch: our choice

    def __getitem__(self, i):
        img, truth = self.pictures[i % len(self.pictures)]      # takes the neurons in turn
        r = torch.randint(0, 512 - SIZE + 1, (1,)).item()       # a random top-left corner,
        c = torch.randint(0, 512 - SIZE + 1, (1,)).item()       # anywhere from 0 to 448
        x = torch.from_numpy(img[r:r + SIZE, c:c + SIZE]).float()
        y = torch.from_numpy(truth[r:r + SIZE, c:c + SIZE]).float()
        if torch.rand(1).item() < 0.5:
            x = x.flip(1)
            y = y.flip(1)
        x = (x - self.mean) / self.sd
        return x[None], y[None]                                 # (1, 64, 64) each: one channel


if __name__ == "__main__":                                      # a quick look; train.py skips this part
    torch.manual_seed(0)
    ds = PatchDataset([3], mean=45.6, sd=35.9)
    for _ in range(3):
        x, y = ds[0]
        print(x.shape, y.shape, round(y.mean().item(), 3))      # y.mean() is the share of neuron pixels