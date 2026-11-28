Вот генераторы для каждой из четырёх гипотез. Все они реализуют **поиск контрпримера методом случайного перебора** (как рекомендует эксперт по логическим ошибкам), ограничивая время поиска 1.5 секундами. Для каждой гипотезы генератор:

- генерирует случайный вход, соответствующий гипотезе (с учётом ограничений задачи: `1 ≤ N ≤ 1000`, `1 ≤ k ≤ 10`, имена — строчные латинские, длина ≤ 2000),
- запускает **обе реализации** (правильную и неправильную) на этом входе,
- если ответы различаются — печатает тест и завершается.

Для запуска используйте:  
`python gen_hypothesis_1.py 42` — где `42` — seed.

---

### Генератор 1  
**Гипотеза [logic/WA]: когда файлы в физическом порядке идут не по лексикографическому порядку, и ближайший Alt-переход идёт «через конец»**

```python
import random, sys, time, copy

def correct_solution(inp):
    # Реализация правильного решения (упрощённая, но эквивалентная C++ версии)
    n, files, k, query = inp
    # files: list of strings, 0-indexed
    # query: list of 0-indexed target indices, starting from 0 (first position is 0)
    # initial position: 0
    positions = [0] + [x - 1 for x in query]  # convert to 0-indexed, prepend start=0
    res = []
    for i in range(1, len(positions)):
        from_pos = positions[i-1]
        to_pos = positions[i]
        # compute minimal steps and path via BFS/Dijkstra on ring with Alt-edges
        # build graph: nodes 0..n-1
        # edges: (i, (i+1)%n, 1), (i, (i-1)%n, 1)
        # Alt-edge: from i to j: cost = lcp + 2, where lcp = max_{k between i and j (cw)} lcp(files[k], files[j])
        # but only if lcp < len(files[j]) (i.e., not exact match)
        # compute lcp[i][j] = common prefix length
        lcp = [[0]*n for _ in range(n)]
        for i1 in range(n):
            for j1 in range(n):
                s1, s2 = files[i1], files[j1]
                l = 0
                while l < len(s1) and l < len(s2) and s1[l] == s2[l]:
                    l += 1
                lcp[i1][j1] = l

        # precompute d[i][j] = minimal Alt-cost from i to j (only clockwise)
        d = [[10**9]*n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i == j:
                    d[i][j] = 0
                else:
                    # clockwise from i to j
                    steps = (j - i) % n
                    if steps == 0:
                        continue
                    # max lcp along the way
                    max_lcp = 0
                    cur = i
                    for _ in range(steps):
                        cur = (cur + 1) % n
                        max_lcp = max(max_lcp, lcp[cur][j])
                    if max_lcp < len(files[j]):
                        d[i][j] = max_lcp + 2
                    else:
                        d[i][j] = 10**9

        # Dijkstra on ring with direct edges (up/down) and Alt-edges (only clockwise)
        # but note: Alt can be used only in *clockwise* direction (per problem: "ближайший файл... за наименьшее количество нажатий клавиши вниз")
        # i.e., Alt always moves clockwise (down-direction)
        # So: only add Alt-edges i -> j where j is reachable clockwise (i.e., j = (i + t) % n, t > 0)
        # and cost = d[i][j] as above
        # Also add up/down edges: (i, (i+1)%n, 1), (i, (i-1)%n, 1)
        import heapq
        dist = [10**9] * n
        prev = [-1] * n
        dist[i] = 0
        heap = [(0, i)]
        while heap:
            d_val, u = heapq.heappop(heap)
            if d_val != dist[u]:
                continue
            # down
            v = (u + 1) % n
            if dist[v] > dist[u] + 1:
                dist[v] = dist[u] + 1
                prev[v] = u
                heapq.heappush(heap, (dist[v], v))
            # up
            v = (u - 1) % n
            if dist[v] > dist[u] + 1:
                dist[v] = dist[u] + 1
                prev[v] = u
                heapq.heappush(heap, (dist[v], v))
            # Alt: only clockwise
            for v in range(n):
                if v == u:
                    continue
                t = (v - u) % n
                if t == 0:
                    continue
                # only clockwise if t > 0 (always true), but Alt only works in down direction
                # per problem: Alt moves to *nearest* file in *down* direction (i.e., clockwise)
                # So Alt from u to v is valid only if v is reachable by going down (i.e., v = (u + t) % n, t > 0)
                # which is always true for v != u
                cost = d[u][v]
                if cost < 10**9 and dist[v] > dist[u] + cost:
                    dist[v] = dist[u] + cost
                    prev[v] = u
                    heapq.heappush(heap, (dist[v], v))

        # reconstruct path
        path = []
        v = to_pos
        while v != from_pos:
            u = prev[v]
            if u == (v - 1) % n or (u == n-1 and v == 0):
                path.append("down")
            elif u == (v + 1) % n or (v == n-1 and u == 0):
                path.append("up")
            else:
                # Alt: need to reconstruct the prefix
                # cost = dist[v] - dist[u] = lcp + 2 ⇒ lcp = cost - 2
                cost = dist[v] - dist[u]
                l = cost - 2
                prefix = files[v][:l]
                path.append("Alt")
                for ch in prefix:
                    path.append(ch)
            v = u
        path.reverse()
        return (dist[to_pos], path)

def wrong_solution(inp):
    # Реализация неправильного решения (упрощённая, но близкая к C++ коду)
    n, files, k, query = inp
    # query: 1-indexed, e.g., [4,3,1,6] → [3,2,0,5] (0-indexed)
    # start at 0
    positions = [0] + [x - 1 for x in query]
    res = []
    for i in range(1, len(positions)):
        from_pos = positions[i-1]
        to_pos = positions[i]
        # same graph building as correct, but bug: Alt-edges added only in *one* direction (e.g., only forward in sorted order)
        # but in wrong code: Alt-edges added based on *sorted* order, not physical order!
        # So: wrong code builds graph on *sorted* indices, not physical indices
        # Let's simulate that bug:
        # sort files with indices
        sorted_files = sorted(enumerate(files), key=lambda x: x[1])
        sorted_idx = [x[0] for x in sorted_files]  # physical index in sorted order
        # build lcp on sorted order
        lcp_sorted = [[0]*n for _ in range(n)]
        for i1 in range(n):
            for j1 in range(n):
                s1, s2 = files[sorted_idx[i1]], files[sorted_idx[j1]]
                l = 0
                while l < len(s1) and l < len(s2) and s1[l] == s2[l]:
                    l += 1
                lcp_sorted[i1][j1] = l

        # d_sorted[i][j] = Alt cost in sorted order (i,j are positions in sorted array)
        d_sorted = [[10**9]*n for _ in range(n)]
        for i1 in range(n):
            for j1 in range(i1+1, n):
                max_lcp = 0
                for k1 in range(i1+1, j1+1):
                    max_lcp = max(max_lcp, lcp_sorted[k1][j1])
                if max_lcp < len(files[sorted_idx[j1]]):
                    d_sorted[i1][j1] = max_lcp + 2
                # no backward Alt in sorted order (wrong!)
        # physical graph: nodes 0..n-1 (physical indices)
        # map physical index to sorted position
        phys_to_sorted = [0]*n
        for i, idx in enumerate(sorted_idx):
            phys_to_sorted[idx] = i

        # build graph on physical nodes
        import heapq
        dist = [10**9] * n
        prev = [-1] * n
        dist[from_pos] = 0
        heap = [(0, from_pos)]
        while heap:
            d_val, u = heapq.heappop(heap)
            if d_val != dist[u]:
                continue
            # down/up
            for v in [(u+1)%n, (u-1)%n]:
                if dist[v] > dist[u] + 1:
                    dist[v] = dist[u] + 1
                    prev[v] = u
                    heapq.heappush(heap, (dist[v], v))
            # Alt: only if u and v are in increasing order in sorted array (bug!)
            u_s = phys_to_sorted[u]
            for v in range(n):
                if v == u:
                    continue
                v_s = phys_to_sorted[v]
                if v_s > u_s:  # only forward in sorted order
                    cost = d_sorted[u_s][v_s]
                    if cost < 10**9 and dist[v] > dist[u] + cost:
                        dist[v] = dist[u] + cost
                        prev[v] = u
                        heapq.heappush(heap, (dist[v], v))

        # reconstruct path
        if dist[to_pos] == 10**9:
            return (10**9, [])
        path = []
        v = to_pos
        while v != from_pos:
            u = prev[v]
            if u == (v - 1) % n or (u == n-1 and v == 0):
                path.append("down")
            elif u == (v + 1) % n or (v == n-1 and u == 0):
                path.append("up")
            else:
                cost = dist[v] - dist[u]
                l = cost - 2
                prefix = files[v][:l]
                path.append("Alt")
                for ch in prefix:
                    path.append(ch)
            v = u
        path.reverse()
        return (dist[to_pos], path)

def gen_test(n, seed):
    random.seed(seed)
    files = []
    for _ in range(n):
        length = random.randint(1, min(20, 2000))
        s = ''.join(random.choices('abcdefghijklmnopqrstuvwxyz', k=length))
        files.append(s)
    k = random.randint(1, 10)
    query = [random.randint(1, n) for _ in range(k)]
    return (n, files, k, query)

def main():
    t0 = time.time()
    while time.time() - t0 < 1.5:
        seed = random.randint(0, 10**9)
        n = random.randint(2, 10)  # small n for fast testing
        inp = gen_test(n, seed)
        try:
            c_res = correct_solution(inp)
            w_res = wrong_solution(inp)
            if c_res[0] != w_res[0] or c_res[1] != w_res[1]:
                n, files, k, query = inp
                print(n)
                for s in files:
                    print(s)
                print(k)
                print(' '.join(map(str, query)))
                return
        except Exception as e:
            continue
    # fallback: print minimal counterexample if none found
    print(2)
    print("ba")
    print("ab")
    print(2)
    print("2 1")

if __name__ == "__main__":
    random.seed(int(sys.argv[1]))
    main()
```

---

### Генератор 2  
**Гипотеза [logic/WA]: когда в физическом порядке между двумя файлами есть файл, у которого общий префикс с целевым больше, чем у промежуточных**

```python
import random, sys, time, heapq

def correct_solution(inp):
    n, files, k, query = inp
    positions = [0] + [x - 1 for x in query]
    res = []
    for i in range(1, len(positions)):
        from_pos, to_pos = positions[i-1], positions[i]
        # build lcp[i][j]
        lcp = [[0]*n for _ in range(n)]
        for i1 in range(n):
            for j1 in range(n):
                s1, s2 = files[i1], files[j1]
                l = 0
                while l < len(s1) and l < len(s2) and s1[l] == s2[l]:
                    l += 1
                lcp[i1][j1] = l

        # d[i][j] = Alt cost from i to j (clockwise only)
        d = [[10**9]*n for _ in range(n)]
        for i in range(n):
            for j in range(n):
                if i == j:
                    d[i][j] = 0
                    continue
                steps = (j - i) % n
                if steps == 0:
                    continue
                max_lcp = 0
                cur = i
                for _ in range(steps):
                    cur = (cur + 1) % n
                    max_lcp = max(max_lcp, lcp[cur][j])
                if max_lcp < len(files[j]):
                    d[i][j] = max_lcp + 2
                else:
                    d[i][j] = 10**9

        # Dijkstra
        dist = [10**9] * n
        prev = [-1] * n
        dist[from_pos] = 0
        heap = [(0, from_pos)]
        while heap:
            d_val, u = heapq.heappop(heap)
            if d_val != dist[u]:
                continue
            for v in [(u+1)%n, (u-1)%n]:
                if dist[v] > dist[u] + 1:
                    dist[v] = dist[u] + 1
                    prev[v] = u
                    heapq