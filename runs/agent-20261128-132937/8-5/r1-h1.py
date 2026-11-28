import random, sys

random.seed(int(sys.argv[1]))

# Гипотеза 1: существует ребро (u, v), где dist_s[u] + 1 == dist_s[v] < dist_s[T],
# и v не лежит на любом кратчайшем пути из S в T

# Построим граф, где:
# - S=1, T=3
# - Есть путь 1-2-3 длины 2 (кратчайший)
# - Есть вершина 4, соединённая с 2: 2-4, но 4 не ведёт к T по кратчайшему пути
# - Добавим ребро 2-4: dist_s[2]=1, dist_s[4]=2, но dist_s[4] + dist_t[4] > dist_s[T]=2
#   => 4 не лежит на кратчайшем пути, но ребро (2,4) будет помечено как используемое в неправильном решении

n = random.randint(4, 6)
m = random.randint(n, min(n + 2, 10))

# Фиксируем S=1, T=3 (нумерация с 1)
s = 1
t = 3

edges = set()

# Добавляем кратчайший путь S -> ... -> T
# Путь длины 2: 1-2-3
edges.add((1, 2))
edges.add((2, 3))

# Добавляем вершину 4, соединённую с 2, но без пути к T короче текущего
if n >= 4:
    edges.add((2, 4))

# Дополнительные рёбра не должны создавать более коротких путей
# Добавим ребро 1-3, чтобы было альтернативное кратчайшее (для разнообразия)
if random.random() < 0.5:
    edges.add((1, 3))

# Добавим ещё одно ребро, чтобы увеличить m, но не нарушить кратчайшие пути
if len(edges) < m and n >= 5:
    # Добавим ребро 3-4 (но тогда 4 будет на кратчайшем пути, что не подходит)
    # Поэтому добавим 1-4 или 4-5, но только если не создаёт короткий путь
    if n >= 5:
        # 4-5
        edges.add((4, 5))

# Ограничиваем m
edges = list(edges)[:m]

# Если m > len(edges), добавим кратные рёбра (допустимо по условию)
while len(edges) < m:
    u = random.randint(1, n)
    v = random.randint(1, n)
    if u != v:
        edges.append((u, v))

# Убедимся, что граф связный (в данном случае он связный по построению)
# Проверим связность (для надёжности)
def is_connected(n, edges):
    from collections import deque
    g = [[] for _ in range(n+1)]
    for u, v in edges:
        g[u].append(v)
        g[v].append(u)
    vis = [False] * (n+1)
    q = deque([1])
    vis[1] = True
    while q:
        u = q.popleft()
        for v in g[u]:
            if not vis[v]:
                vis[v] = True
                q.append(v)
    return all(vis[1:])

if not is_connected(n, edges):
    # Просто добавим недостающие рёбра до связности
    g = [[] for _ in range(n+1)]
    for u, v in edges:
        g[u].append(v)
        g[v].append(u)
    for i in range(2, n+1):
        if not g[i]:
            j = random.randint(1, i-1)
            edges.append((i, j))
            g[i].append(j)
            g[j].append(i)

# Удалим дубликаты и обрежем до m
edges = list(set(edges))[:m]

# Вывод
print(n, len(edges))
for u, v in edges:
    print(u, v)
print(s, t)
