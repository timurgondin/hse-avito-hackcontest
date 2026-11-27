import random, sys, time

random.seed(int(sys.argv[1]))

# Генерируем все числа Фибоначчи, не превышающие 10^6 (достаточно для поиска коллизий по mod 100000)
fib_mods = {}
a, b = 1, 1
fib_list = [1]
fib_mods[1] = [1]
for _ in range(10000):
    a, b = b, a + b
    if a > 10**6:
        break
    fib_list.append(a)
    r = a % 100000
    if r not in fib_mods:
        fib_mods[r] = []
    fib_mods[r].append(a)

# Ищем число, не входящее в fib_list, но с тем же остатком mod 100000
# Проверяем числа вида k*100000 + r, где r — остаток, у которого есть хотя бы два Фибоначчи
candidates = []
for r, vals in fib_mods.items():
    if len(vals) >= 2:
        # Возьмём r и построим не-Фибоначчи с таким остатком
        # Например, r + 100000 * (10**4) — гарантированно > max(vals), но не Фибоначчи
        candidate = r + 100000 * 1000000  # 10^6 * 10^5 = 10^11 — безопасно
        # Убедимся, что candidate не Фибоначчи (проверим через множество fib_set)
        fib_set = set(fib_list)
        if candidate not in fib_set:
            candidates.append(candidate)

if not candidates:
    # Fallback: просто возьмём случайное число с остатком r, где r — частый
    for r in sorted(fib_mods.keys(), key=lambda x: len(fib_mods[x]), reverse=True)[:5]:
        for k in range(1, 100):
            candidate = r + 100000 * k
            if candidate not in fib_set:
                candidates.append(candidate)
                break
        if candidates:
            break

# Выбираем случайное подходящее число
candidate = random.choice(candidates)

# Генерируем тест: одно число — candidate, и одно число — соответствующее Фибоначчи (чтобы не было тривиального "No")
n = 2
print(n)
print(candidate)
print(random.choice(fib_mods[candidate % 100000]))
