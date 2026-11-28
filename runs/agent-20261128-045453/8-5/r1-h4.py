import random, sys

random.seed(int(sys.argv[1]))

# Строим "бабочку": S=0, T=2, через 1 и 3
# 0–1–2 и 0–3–2 — два кратчайших пути длины 2
edges = [(0, 1), (1, 2), (0, 3), (3, 2)]

# Добавим случайное число лишних рёбер, не влияющих на кратчайшие пути
extra = random.randint(0, 2)
for _ in range(extra):
    u, v = random.randint(0, 3), random.randint(0, 3)
    if u != v and (min(u, v), max(u, v)) not in [(min(a, b), max(a, b)) for a, b in edges]:
        edges.append((u, v))

n = 4
m = len(edges)
s = 0
t = 2

print(n, m)
for u, v in edges:
    print(u + 1, v + 1)
print(s + 1, t + 1)
