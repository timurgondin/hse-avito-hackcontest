import random, sys

random.seed(int(sys.argv[1]))

n = 3
m = 4
s = 1
t = 3

edges = [
    (1, 2),
    (1, 2),  # кратное ребро S–u
    (2, 3),
    (2, 3),  # кратное ребро u–T
]

print(n, m)
for u, v in edges:
    print(u, v)
print(s, t)
