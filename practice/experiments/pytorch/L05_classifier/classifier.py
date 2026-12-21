import torch
from torch import nn

print(torch.exp(torch.tensor([0.0, 1.0, 2.0, -1.0])))
print(torch.log(torch.tensor([1.0, 0.5, 0.1, 0.01])))

logits = torch.tensor([[2.0, 0.5]])    # invented scores for ONE vertex: [axon score, dendrite score]
label = torch.tensor([0])              # invented: this vertex is truly axon (class 0)

probs = torch.softmax(logits, dim=1)   # dim=1: across the two classes in each row
print(probs)
print(-torch.log(probs[0, 0]))         # row 0, class 0: the right class's probability

loss_fn = nn.CrossEntropyLoss()
print(loss_fn(logits, label))

print(loss_fn(logits, torch.tensor([1])))   # invented: pretend this vertex is truly dendrite (class 1)
print(loss_fn(torch.tensor([[0.0, 0.0]]), torch.tensor([0])))   # invented: pretend this vertex is truly axon (class 0)
print(loss_fn(torch.tensor([[5.0, 0.5]]), torch.tensor([0])))   # invented: pretend this vertex is truly axon (class 0)

# ---------------------------------------------------------------------------------------------
print("\n --- Core idea 2: train it, then report accuracy ---")

# invented vertices. column 0: path from the soma (µm), column 1: radius (µm)
feats = torch.tensor([
    [ 20.0, 0.75], [ 50.0, 0.45], [100.0, 0.28], [180.0, 0.22],
    [260.0, 0.20], [340.0, 0.20], [420.0, 0.20],                    # rows 0-6: axon
    [ 20.0, 1.50], [ 50.0, 1.10], [ 90.0, 0.80], [130.0, 0.60],
    [170.0, 0.48], [210.0, 0.40], [250.0, 0.36],                    # rows 7-13: dendrite
])
labels = torch.tensor([0, 0, 0, 0, 0, 0, 0, 1, 1, 1, 1, 1, 1, 1])   # 0 = axon, 1 = dendrite

mean = feats.mean(dim=0)          # dim=0 collapses the rows: one mean per column
sd = feats.std(dim=0)             # one SD per column
print(mean, sd)
x = (feats - mean) / sd           # (14, 2), standardised

model = nn.Linear(2, 2)           # 2 numbers in per vertex, 2 scores out
with torch.no_grad():             # start from all zeros so your numbers match mine
    model.weight.fill_(0.0)       # fill_ : overwrite in place (the _ again)
    model.bias.fill_(0.0)

opt = torch.optim.SGD(model.parameters(), lr=0.5)

for step in range(1, 201):
    opt.zero_grad()
    logits = model(x)                           # (14, 2): two scores per vertex
    loss = loss_fn(logits, labels)
    loss.backward()
    opt.step()
    if step in (1, 10, 50, 100, 200):
        pred = logits.argmax(dim=1)             # (14,): predicted class per vertex
        acc = (pred == labels).float().mean()   # True/False -> 1.0/0.0 -> fraction right
        print(step, round(loss.item(), 4), round(acc.item(), 3))

print(pred)
print(labels)


new = torch.tensor([[500.0, 0.20]])   # invented: one new vertex, [path µm, radius µm]
new_x = (new - mean) / sd             # standardise the new vertex using the same parameters
new_logits = model(new_x)
print(new_x)
print(new_logits)

new_probs = torch.softmax(new_logits, dim=1)
print(new_probs)

# ---------------------------------------------------------------------------------------------
print("\n --- Core idea 3: ReLU lets the boundary bend ---")

torch.manual_seed(0)              # same random starting weights on every run (a black box until L07)
net = nn.Sequential(              # a model made by listing layers: x runs through them in order
    nn.Linear(2, 8),              # 2 inputs -> 8 hidden numbers per vertex
    nn.ReLU(),                    # keep positives, zero the rest
    nn.Linear(8, 2),              # 8 hidden numbers -> 2 class scores
)
opt = torch.optim.SGD(net.parameters(), lr=0.5)

for step in range(1, 201):
    opt.zero_grad()
    logits = net(x)
    loss = loss_fn(logits, labels)
    loss.backward()
    opt.step()
    if step in (1, 10, 25, 50, 100, 200):
        pred = logits.argmax(dim=1)
        acc = (pred == labels).float().mean()
        print(step, round(loss.item(), 4), round(acc.item(), 3))

print(pred)
print(labels)
print(torch.softmax(net(new_x), dim=1))










