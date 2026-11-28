import random, sys, time

random.seed(int(sys.argv[1]))

def gen():
    # Генерируем случайный тест с n=2..10, файлами длиной 1..10, k=1..3
    n = random.randint(2, 10)
    files = []
    for _ in range(n):
        length = random.randint(1, 10)
        s = ''.join(random.choices('abcdefghijklmnopqrstuvwxyz', k=length))
        files.append(s)
    # Убедимся, что имена различны
    while len(set(files)) != n:
        files = []
        for _ in range(n):
            length = random.randint(1, 10)
            s = ''.join(random.choices('abcdefghijklmnopqrstuvwxyz', k=length))
            files.append(s)
    k = random.randint(1, 3)
    # Запросы: от 1 до n, включительно
    query = [random.randint(1, n) for _ in range(k)]
    return n, files, k, query

def print_test(n, files, k, query):
    print(n)
    for s in files:
        print(s)
    print(k)
    print(' '.join(map(str, query)))

# Ищем контрпример, сравнивая с правильным решением (упрощённым)
# Правильное решение: для каждой пары (i, j) считает min cost как min(
#   dist_down, dist_up, min_{prefix_len} (prefix_len + 2) если есть совпадение
# )
# Мы реализуем его напрямую.

def correct_cost(n, files, i, j):
    # i, j — индексы от 0 до n-1
    if i == j:
        return 0, []
    # 1. down
    d_down = (j - i) % n
    # 2. up
    d_up = (i - j) % n
    best = min(d_down, d_up)
    best_path = []
    if d_down == best:
        best_path = ['down'] * d_down
    else:
        best_path = ['up'] * d_up
    # 3. Alt
    for prefix_len in range(1, len(files[i]) + 1):
        prefix = files[i][:prefix_len]
        # найти ближайший файл вниз, начинающийся с prefix
        for offset in range(1, n):
            idx = (i + offset) % n
            if files[idx].startswith(prefix):
                cost = prefix_len + 1  # Alt + prefix_len букв
                if cost < best:
                    best = cost
                    path = ['Alt'] + list(prefix)
                    best_path = path
                break
    return best, best_path

def simulate_query(n, files, path):
    # path: список индексов (0..n-1), начиная с 0
    total = 0
    for i in range(len(path) - 1):
        cost, _ = correct_cost(n, files, path[i], path[i+1])
        total += cost
    return total

t0 = time.time()
while time.time() - t0 < 1.5:
    n, files, k, query = gen()
    # Правильное решение: для каждого шага считает оптимальный путь
    # Неправильное решение: использует граф, где рёбра между i и j добавляются по правилу:
    #   d[i][j] = lcp[i][j] + 2, если lcp[i][j] < len(files[j])
    # Но в неправильном решении lcp[i][j] вычисляется как common(files[i], files[j]),
    # а не как max LCP в лексикографическом диапазоне — это и есть ошибка.
    # Мы симулируем неправильное решение: строим граф, где ребро i->j вес = lcp(files[i], files[j]) + 2,
    # если lcp < len(files[j]), иначе INF.
    # Потом запускаем Dijkstra и сравниваем с правильным.

    # Построим граф неправильного решения
    INF = 10**9
    dist_wrong = [[INF]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i == j:
                dist_wrong[i][j] = 0
            else:
                # down/up
                d_down = (j - i) % n
                d_up = (i - j) % n
                dist_wrong[i][j] = min(dist_wrong[i][j], d_down, d_up)
                # Alt: lcp(files[i], files[j]) + 2, если lcp < len(files[j])
                l = 0
                while l < len(files[i]) and l < len(files[j]) and files[i][l] == files[j][l]:
                    l += 1
                if l < len(files[j]):
                    dist_wrong[i][j] = min(dist_wrong[i][j], l + 2)

    # Правильное решение: для каждой пары считаем оптимальный путь (см. correct_cost)
    dist_correct = [[INF]*n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            cost, _ = correct_cost(n, files, i, j)
            dist_correct[i][j] = cost

    # Проверим, совпадают ли все пары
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

# Если не нашли — печатаем любой тест (на всякий случай)
n, files, k, query = gen()
print_test(n, files, k, query)
