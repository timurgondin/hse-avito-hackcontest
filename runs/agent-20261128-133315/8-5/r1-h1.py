import random, sys
random.seed(int(sys.argv[1]))

n = random.randint(4, 6)
m = random.randint(n, min(n * (n - 1) // 2, 10))

# Строим граф с двумя разными кратчайшими путями S->T длины 2
# Пусть S=1, T=n. Добавим путь 1-2-n и 1-3-n (оба длины 2)
edges = set()
edges.add((1, 2))
edges.add((2, n))
edges.add((1, 3))
edges.add((3, n))

# Добавим ещё несколько случайных рёбер, чтобы m было выполнено
while len(edges) < m:
    u = random.randint(1, n)
    v = random.randint(1, n)
    if u == v:
        continue
    u, v = sorted((u, v))
    edges.add((u, v))

edges = list(edges)
random.shuffle(edges)

# Убедимся, что граф связный (в данном случае гарантировано, т.к. есть 1-2-n и 1-3-n)
# Генерируем S и T так, чтобы они были разными и лежали на "разветвлении"
s, t = 1, n

print(n, len(edges))
for u, v in edges:
    print(u, v)
print(s, t)
