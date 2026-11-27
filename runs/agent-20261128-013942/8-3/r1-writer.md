### Генератор 1
```python
import random
import sys
import time

def correct_solution(n, m, edges, s, t):
    INF = 10**9
    from collections import deque
    g = [[] for _ in range(n+1)]
    for u, v in edges:
        g[u].append(v)
        g[v].append(u)
    
    dist_s = [INF] * (n+1)
    dist_s[s] = 0
    q = deque([s])
    while q:
        u = q.popleft()
        for v in g[u]:
            if dist_s[v] == INF:
                dist_s[v] = dist_s[u] + 1
                q.append(v)
    
    dist_t = [INF] * (n+1)
    dist_t[t] = 0
    q = deque([t])
    while q:
        u = q.popleft()
        for v in g[u]:
            if dist_t[v] == INF:
                dist_t[v] = dist_t[u] + 1
                q.append(v)
    
    shortest = dist_s[t]
    on_shortest = 0
    for i, (u, v) in enumerate(edges):
        if u < v:
            if dist_s[u] + 1 + dist_t[v] == shortest or dist_s[v] + 1 + dist_t[u] == shortest:
                on_shortest += 1
    return m - on_shortest

def wrong_solution(n, m, edges, s, t):
    INF = 10**9
    from collections import deque
    g = [[] for _ in range(n+1)]
    for u, v in edges:
        g[u].append(v)
        g[v].append(u)
    
    dist_s = [-1] * (n+1)
    dist_s[s] = 0
    q = deque([s])
    while q:
        u = q.popleft()
        for v in g[u]:
            if dist_s[v] == -1:
                dist_s[v] = dist_s[u] + 1
                q.append(v)
    
    dist_t = [-1] * (n+1)
    dist_t[t] = 0
    q = deque([t])
    while q:
        u = q.popleft()
        for v in g[u]:
            if dist_t[v] == -1:
                dist_t[v] = dist_t[u] + 1
                q.append(v)
    
    shortest = dist_s[t]
    extra = 0
    for u, v in edges:
        on_path = False
        if dist_s[u] != -1 and dist_t[v] != -1:
            if dist_s[u] + 1 + dist_t[v] == shortest:
                on_path = True
        if dist_s[v] != -1 and dist_t[u] != -1:
            if dist_s[v] + 1 + dist_t[u] == shortest:
                on_path = True
        if not on_path:
            extra += 1
    return extra

def generate_small_test():
    # Генерируем случайный связный граф с малым числом вершин и рёбер
    n = random.randint(2, 8)
    # Сначала строим дерево, чтобы гарантировать связность
    edges = []
    parent = list(range(n+1))
    
    def find(x):
        if parent[x] != x:
            parent[x] = find(parent[x])
        return parent[x]
    
    def union(x, y):
        px, py = find(x), find(y)
        if px != py:
            parent[px] = py
            return True
        return False
    
    # Добавляем n-1 случайных рёбер для связности
    available = []
    for i in range(1, n+1):
        for j in range(i+1, n+1):
            available.append((i, j))
    random.shuffle(available)
    
    for u, v in available:
        if union(u, v):
            edges.append((u, v))
            if len(edges) == n-1:
                break
    
    # Добавляем дополнительные рёбра
    m_min = n - 1
    m_max = min(n*(n-1)//2, 20)
    m = random.randint(m_min, m_max)
    while len(edges) < m:
        u, v = random.randint(1, n), random.randint(1, n)
        if u != v and (u, v) not in edges and (v, u) not in edges:
            edges.append((u, v))
    
    # Выбираем s и t
    s, t = random.sample(range(1, n+1), 2)
    
    return n, m, edges, s, t

random.seed(int(sys.argv[1]))
t0 = time.time()
best = None

while time.time() - t0 < 1.5:
    n, m, edges, s, t = generate_small_test()
    try:
        correct_ans = correct_solution(n, m, edges, s, t)
        wrong_ans = wrong_solution(n, m, edges, s, t)
        if correct_ans != wrong_ans:
            best = (n, m, edges, s, t)
            break
    except:
        continue

if best is None:
    # Если не нашли контрпример за время, генерируем любой валидный тест
    n, m, edges, s, t = generate_small_test()

n, m, edges, s, t = best if best else generate_small_test()

print(n, m)
for u, v in edges:
    print(u, v)
print(s, t)
```