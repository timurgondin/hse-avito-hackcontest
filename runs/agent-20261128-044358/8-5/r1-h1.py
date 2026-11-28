import random, sys

random.seed(int(sys.argv[1]))

n = 4
m = 5
s = 1
t = 4

edges = [
    (1, 2),  # S–u
    (2, 4),  # u–T
    (1, 3),  # S–v
    (3, 4),  # v–T
    (2, 3),  # u–v (лишнее, чтобы граф был связным и не упрощался)
]

print(n, m)
for u, v in edges:
    print(u, v)
print(s, t)
