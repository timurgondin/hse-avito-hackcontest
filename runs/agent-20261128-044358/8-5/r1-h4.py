import random, sys

random.seed(int(sys.argv[1]))

n = 2
m = 2
s = 1
t = 2

edges = [
    (1, 2),
    (1, 2),
]

print(n, m)
for u, v in edges:
    print(u, v)
print(s, t)
