import random, sys, time

random.seed(int(sys.argv[1]))

def gen():
    n = random.randint(2, 10)
    files = []
    for _ in range(n):
        length = random.randint(1, 8)
        s = ''.join(random.choices('abc', k=length))
        files.append(s)
    while len(set(files)) != n:
        files = []
        for _ in range(n):
            length = random.randint(1, 8)
            s = ''.join(random.choices('abc', k=length))
            files.append(s)
    k = random.randint(1, 3)
    query = [random.randint(1, n) for _ in range(k)]
    return n, files, k, query

def print_test(n, files, k, query):
    print(n)
    for s in files:
        print(s)
    print(k)
    print(' '.join(map(str, query)))

# Правильное решение: для каждой пары (i, j) считает min(
#   (j-i) % n, (i-j) % n, min_{prefix_len} (prefix_len + 2) если есть файл, начинающийся с prefix
# )
def correct_cost(n, files, i, j):
    if i == j:
        return 0
    d_down = (j - i) % n
    d_up = (i - j) % n
    best = min(d_down, d_up)
    # Alt: ищем ближайший файл вниз, начинающийся с любого префикса files[i]
    for l in range(1, len(files[i]) + 1):
        prefix = files[i][:l]
        for offset in range(1, n):
            idx = (i + offset) % n
            if files[idx].startswith(prefix):
                cost = l + 1
                if cost < best:
                    best = cost
                break
    return best

# Неправильное решение: строит граф, где рёбра i->j добавляются только если j > i (или наоборот),
# и не учитывает цикличность: например, добавляет ребро n->1, но не 1->n, или наоборот.
# Мы симулируем это: строим граф, где ребро i->j добавляется только если j == i+1 или j == i-1 (mod n),
# и Alt-рёбра добавляются только в одну сторону (например, только для j > i).
INF = 10**9

def wrong_graph(n, files):
    dist = [[INF]*n for _ in range(n)]
    for i in range(n):
        dist[i][i] = 0
        # down/up
        dist[i][(i+1)%n] = 1
        dist[i][(i-1)%n] = 1
        # Alt: только если j > i (в лексикографическом порядке? или по индексу?)
        # В неправильном решении: добавляется ребро i->j, если j > i и lcp < len(files[j])
        for j in range(i+1, n):
            l = 0
            while l < len(files[i]) and l < len(files[j]) and files[i][l] == files[j][l]:
                l += 1
            if l < len(files[j]):
                dist[i][j] = min(dist[i][j], l + 2)
    return dist

t0 = time.time()
while time.time() - t0 < 1.5:
    n, files, k, query = gen()
    # Правильное расстояние между всеми парами
    dist_correct = [[INF]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            dist_correct[i][j] = correct_cost(n, files, i, j)

    # Неправильное расстояние
    dist_wrong = wrong_graph(n, files)
    # Применим Floyd-Warshall для обоих, чтобы получить кратчайшие пути между всеми парами
    for k_ in range(n):
        for i in range(n):
            for j in range(n):
                dist_correct[i][j] = min(dist_correct[i][j], dist_correct[i][k_] + dist_correct[k_][j])
                dist_wrong[i][j] = min(dist_wrong[i][j], dist_wrong[i][k_] + dist_wrong[k_][j])

    # Ищем пару (i, j), где расстояния различаются
    ok = True
    for i in range(n):
        for j in range(n):
            if dist_correct[i][j] != dist_wrong[i][j]:
                ok = False
                break
        if not ok:
            break

    if not ok:
        print_test(n, files, k, query)
        sys.exit(0)

# Fallback
n, files, k, query = gen()
print_test(n, files, k, query)
