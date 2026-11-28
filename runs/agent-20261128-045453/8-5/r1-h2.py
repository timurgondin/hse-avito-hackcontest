import random, sys

random.seed(int(sys.argv[1]))

n = 2
m = random.randint(2, 5)  # 2..5 кратных рёбер между 1 и 2

s = 1
t = 2

print(n, m)
for _ in range(m):
    print(1, 2)
print(s, t)
