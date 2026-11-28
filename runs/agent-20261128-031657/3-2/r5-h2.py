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