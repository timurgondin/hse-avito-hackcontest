import random
import sys

random.seed(int(sys.argv[1]))

MOD = 100000

# Генерируем числа Фибоначчи до 5000 цифр
def gen_fibs(max_digits=5000):
    fibs = []
    a, b = 1, 1
    while len(str(a)) <= max_digits:
        fibs.append(a)
        a, b = b, a + b
    return set(fibs)

fibs_set = gen_fibs()

# Ищем контрпример: x — Фибоначчи, y — не Фибоначчи, x % MOD == y % MOD
def find_collision():
    # Сначала соберём отображение: остаток → список Фибоначчи с этим остатком
    rem_to_fib = {}
    for f in fibs_set:
        r = f % MOD
        if r not in rem_to_fib:
            rem_to_fib[r] = []
        rem_to_fib[r].append(f)
    
    # Для каждого остатка с ≥1 Фибоначчи ищем не-Фибоначчи с тем же остатком
    # Генерируем случайные числа с нужным остатком, проверяем, не Фибоначчи ли они
    for r, fibs in rem_to_fib.items():
        if not fibs:
            continue
        # Берём случайное Фибоначчи из списка
        x = random.choice(fibs)
        # Генерируем y = x + k * MOD, y ≠ x, y не Фибоначчи
        # Пробуем несколько k
        for k in random.sample(range(1, 1000), min(500, 1000)):
            y = x + k * MOD
            if y in fibs_set:
                continue
            if len(str(y)) <= 5000:
                return x, y
    return None, None

x, y = find_collision()

# Если не нашли — генерируем "случайный" тест, где есть дубликат по модулю
if x is None:
    # Генерируем случайное число Фибоначчи и случайное число с тем же остатком
    fibs = list(fibs_set)
    x = random.choice(fibs)
    r = x % MOD
    # Генерируем случайное число с тем же остатком, не Фибоначчи
    while True:
        # Случайное число длиной до 5000 цифр
        digits = random.randint(1, 5000)
        base = 10 ** (digits - 1)
        y = base + random.randint(0, 9 * base)  # случайное число с digits цифр
        y = y - (y % MOD) + r  # приводим к нужному остатку
        if y != x and y not in fibs_set:
            break

# Формируем тест: N=2, числа x и y
print(2)
print(x)
print(y)
