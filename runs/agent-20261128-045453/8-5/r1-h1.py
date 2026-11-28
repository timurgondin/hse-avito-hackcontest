import random, sys

random.seed(int(sys.argv[1]))

n = random.randint(3, 6)
m = random.randint(n, n + 2)

edges = []
adj = [[] for _ in range(n)]
for i in range(n - 1):
    u, v = i, i + 1
    edges.append((u, v))
    adj[u].append(v)
    adj[v].append(u)

# Добавляем альтернативный путь длины 2 между 0 и 2
if n >= 3:
    u, v = 0, 2
    edges.append((u, v))
    adj[u].append(v)
    adj[v].append(u)

# Добавляем лишнее ребро, не влияющее на кратчайшие пути
if m > len(edges):
    u, v = random.randint(0, n - 1), random.randint(0, n - 1)
    while u == v or (min(u, v), max(u, v)) in [(min(a, b), max(a, b)) for a, b in edges]:
        u, v = random.randint(0, n - 1), random.randint(0, n - 1)
    edges.append((u, v))

# Перемешиваем рёбра
random.shuffle(edges)

s = 0
t = n - 1

print(n, len(edges))
for u, v in edges:
    print(u + 1, v + 1)
print(s + 1, t + 1)
