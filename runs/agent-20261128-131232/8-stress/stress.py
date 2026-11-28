import sys
import random
from collections import deque

def generate_test(seed):
    random.seed(seed)
    
    # Генерируем случайный связный граф
    # Сначала создадим остовное дерево, затем добавим лишние рёбра
    N = random.randint(2, min(10**5, 100))  # Для тестов маленьких — ограничим N до 100
    M_min = N - 1
    M_max = min(10**5, 500)  # Для маленьких тестов ограничим M
    M = random.randint(M_min, M_max)
    
    # Генерируем остовное дерево (дерево на N вершинах)
    edges = []
    # Создадим случайное дерево через Prüfer code или просто случайное дерево
    # Простой способ: добавляем вершины по одной, соединяя с случайной уже существующей
    parent = [0] * (N + 1)
    for i in range(2, N + 1):
        p = random.randint(1, i - 1)
        parent[i] = p
        edges.append((p, i))
    
    # Добавляем остальные рёбра (M - (N-1) штук)
    existing = set()
    for a, b in edges:
        existing.add((min(a, b), max(a, b)))
    
    attempts = 0
    while len(edges) < M and attempts < 10 * M:
        attempts += 1
        u = random.randint(1, N)
        v = random.randint(1, N)
        if u == v:
            continue
        edge = (min(u, v), max(u, v))
        if edge not in existing:
            existing.add(edge)
            edges.append((u, v))
    
    # Если не хватило рёбер, уменьшим M
    if len(edges) < M:
        M = len(edges)
    
    # Выбираем S и T случайно, но не равные
    S = random.randint(1, N)
    T = random.randint(1, N)
    while T == S:
        T = random.randint(1, N)
    
    # Генерируем вывод
    # Для этого нужно посчитать количество лишних рёбер
    # Построим граф и найдём кратчайшие пути
    adj = [[] for _ in range(N + 1)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    
    # BFS из S
    dist_s = [-1] * (N + 1)
    dist_s[S] = 0
    q = deque([S])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if dist_s[v] == -1:
                dist_s[v] = dist_s[u] + 1
                q.append(v)
    
    # BFS из T
    dist_t = [-1] * (N + 1)
    dist_t[T] = 0
    q = deque([T])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if dist_t[v] == -1:
                dist_t[v] = dist_t[u] + 1
                q.append(v)
    
    # Длина кратчайшего пути
    d = dist_s[T]
    
    # Ребро (u, v) лежит в каком-то кратчайшем пути, если
    # dist_s[u] + 1 + dist_t[v] == d или dist_s[v] + 1 + dist_t[u] == d
    extra_edges = 0
    for a, b in edges:
        if dist_s[a] + 1 + dist_t[b] == d or dist_s[b] + 1 + dist_t[a] == d:
            # Это ребро может быть в кратчайшем пути
            pass
        else:
            extra_edges += 1
    
    # Выводим тест
    print(N, M)
    for a, b in edges:
        print(a, b)
    print(S, T)

if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    generate_test(int(sys.argv[1]))
