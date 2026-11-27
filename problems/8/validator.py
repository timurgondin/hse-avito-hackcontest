import sys

def validate():
    data = sys.stdin.read().split()
    idx = 0
    
    # Первая строка содержит целые числа N и M (2 ≤ N ≤ 10^5, 1 ≤ M ≤ 10^5)
    if idx + 2 > len(data):
        sys.exit("Ожидается строка с N и M")
    try:
        N = int(data[idx]); M = int(data[idx+1])
        idx += 2
    except ValueError:
        sys.exit("Ожидается целое число N и M в первой строке")
    
    if not (2 <= N <= 10**5):
        sys.exit("N должно быть в диапазоне [2, 10^5]")
    if not (1 <= M <= 10**5):
        sys.exit("M должно быть в диапазоне [1, 10^5]")
    
    # Следующие M строк описывают рёбра графа
    edges = []
    for i in range(M):
        if idx + 2 > len(data):
            sys.exit(f"Ожидается {i+1}-е ребро")
        try:
            a = int(data[idx]); b = int(data[idx+1])
            idx += 2
        except ValueError:
            sys.exit(f"Ожидается два целых числа в строке {i+2}")
        
        # Каждое ребро содержит целые числа A_i и B_i (1 ≤ A_i, B_i ≤ N, A_i ≠ B_i)
        if not (1 <= a <= N and 1 <= b <= N):
            sys.exit(f"Вершины ребра {i+1} должны быть в диапазоне [1, N]")
        if a == b:
            sys.exit(f"Ребро {i+1} не может соединять вершину с самой собой")
        edges.append((a, b))
    
    # Следующая строка содержит различные целые числа S и T (1 ≤ S, T ≤ N, S ≠ T)
    if idx + 2 > len(data):
        sys.exit("Ожидается строка с S и T")
    try:
        S = int(data[idx]); T = int(data[idx+1])
        idx += 2
    except ValueError:
        sys.exit("Ожидается два целых числа S и T")
    
    if not (1 <= S <= N and 1 <= T <= N):
        sys.exit("S и T должны быть в диапазоне [1, N]")
    if S == T:
        sys.exit("S и T должны быть различны")
    
    # Проверка: граф связен (гарантируется в условии)
    # Поскольку проверка связности требует алгоритма, реализуем её
    # Построим список смежности
    adj = [[] for _ in range(N+1)]
    for a, b in edges:
        adj[a].append(b)
        adj[b].append(a)
    
    # BFS для проверки связности
    visited = [False] * (N+1)
    from collections import deque
    q = deque([1])
    visited[1] = True
    count = 1
    while q:
        u = q.popleft()
        for v in adj[u]:
            if not visited[v]:
                visited[v] = True
                count += 1
                q.append(v)
    
    if count != N:
        sys.exit("Граф должен быть связным")
    
    # Проверка: больше нет данных
    if idx != len(data):
        sys.exit("Лишние данные в конце ввода")

if __name__ == "__main__":
    validate()
