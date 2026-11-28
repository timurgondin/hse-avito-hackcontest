import random, sys

random.seed(int(sys.argv[1]))

n = random.randint(4, 6)
# Строим цикл длины n: 0-1-2-...-(n-1)-0
edges = []
for i in range(n):
    u, v = i, (i + 1) % n
    edges.append((u, v))

# Добавляем одно ребро, чтобы сделать путь S→T короче через "диагональ"
if n >= 4:
    u, v = 0, n // 2
    if (min(u, v), max(u, v)) not in [(min(a, b), max(a, b)) for a, b in edges]:
        edges.append((u, v))

# Убедимся, что m не превышает лимит
m = min(len(edges), 10)
edges = edges[:m]

s = 0
t = n // 2  # S и T — концы "диагонали"

print(n, m)
for u, v in edges:
    print(u + 1, v + 1)
print(s + 1, t + 1)
