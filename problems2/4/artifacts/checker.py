def check(inp: str, out: str, ref: str) -> bool:
    # Парсим вход
    lines = inp.strip().splitlines()
    if not lines:
        return False
    try:
        N, W, L = map(int, lines[0].split())
    except:
        return False
    
    blocks = []
    for i in range(1, 1 + N):
        try:
            coords = list(map(int, lines[i].split()))
            if len(coords) != 6:
                return False
            blocks.append(coords)
        except:
            return False
    
    # Парсим выход
    out_lines = out.strip().splitlines()
    if not out_lines:
        return False
    
    if out_lines[0] == "NO":
        ref_lines = ref.strip().splitlines()
        if ref_lines[0] == "NO":
            return True
        else:
            return False
    
    if out_lines[0] != "YES":
        return False
    
    if len(out_lines) < 2:
        return False
    
    try:
        k = int(out_lines[1])
    except:
        return False
    
    if k <= 0 or k > N:
        return False
    
    selected_indices = []
    for i in range(2, 2 + k):
        try:
            idx = int(out_lines[i])
        except:
            return False
        if not (1 <= idx <= N):
            return False
        selected_indices.append(idx - 1)
    
    if len(selected_indices) != len(set(selected_indices)):
        return False
    
    # Проверка: объединение проекций на XY покрывает [0,W]x[0,L]
    union_x1, union_y1 = float('inf'), float('inf')
    union_x2, union_y2 = float('-inf'), float('-inf')
    for idx in selected_indices:
        x1, y1, z1, x2, y2, z2 = blocks[idx]
        union_x1 = min(union_x1, x1)
        union_y1 = min(union_y1, y1)
        union_x2 = max(union_x2, x2)
        union_y2 = max(union_y2, y2)
    
    if not (union_x1 <= 0 and union_y1 <= 0 and union_x2 >= W and union_y2 >= L):
        return False
    
    # Проверка связности по склейке: пересечение по XY площадь > 0 и по Z длина > 0
    k = len(selected_indices)
    adj = [[] for _ in range(k)]
    for i in range(k):
        x1_i, y1_i, z1_i, x2_i, y2_i, z2_i = blocks[selected_indices[i]]
        for j in range(i+1, k):
            x1_j, y1_j, z1_j, x2_j, y2_j, z2_j = blocks[selected_indices[j]]
            x_overlap = max(0, min(x2_i, x2_j) - max(x1_i, x1_j))
            y_overlap = max(0, min(y2_i, y2_j) - max(y1_i, y1_j))
            z_overlap = max(0, min(z2_i, z2_j) - max(z1_i, z1_j))
            if x_overlap > 0 and y_overlap > 0 and z_overlap > 0:
                adj[i].append(j)
                adj[j].append(i)
    
    if k == 0:
        return False
    visited = [False] * k
    from collections import deque
    q = deque([0])
    visited[0] = True
    while q:
        u = q.popleft()
        for v in adj[u]:
            if not visited[v]:
                visited[v] = True
                q.append(v)
    
    if not all(visited):
        return False
    
    # Сравнение с ref
    ref_lines = ref.strip().splitlines()
    if ref_lines[0] == "NO":
        return False
    
    try:
        ref_k = int(ref_lines[1])
    except:
        return False
    
    if k != ref_k:
        return False
    
    return True
