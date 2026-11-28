import random, sys

random.seed(int(sys.argv[1]))

n = 4
m = 4
s = 1
t = 4

edges = [
    (1, 2),
    (1, 3),
    (2, 4),
    (3, 4),
]

print(n, m)
for u, v in edges:
    print(u, v)
print(s, t)
