import random, sys

if hasattr(sys, "set_int_max_str_digits"):
    sys.set_int_max_str_digits(0)

random.seed(int(sys.argv[1]))

# Генерируем число >= 10^15 (>=16 десятичных цифр), которое является точным квадратом (5*n^2 ± 4)
# Чтобы sqrt(5*n^2 ± 4) был целым, нужно, чтобы 5*n^2 ± 4 = k^2 => k^2 - 5*n^2 = ±4
# Это уравнение Пелля: x^2 - 5*y^2 = ±4, где y = n, x = k
# Известно, что решения даются через числа Фибоначчи: F_{2m} и L_{2m} (числа Люка)
# Но проще: сгенерируем n = F_k для достаточно большого k, тогда 5*n^2 ± 4 — точные квадраты
# Однако, чтобы гарантировать, что n — число Фибоначчи, но sqrt(5*n^2 ± 4) будет вычисляться неточно в float,
# возьмём n = F_k для k ~ 75..80, где F_k ~ 1e15..1e16, и float теряет точность.

# Генерируем число Фибоначчи с ~16+ десятичными цифрами
def gen_fib_with_digits(min_digits=16, max_digits=17):
    a, b = 1, 1
    while True:
        a, b = b, a + b
        s = str(a)
        if len(s) >= min_digits and len(s) <= max_digits:
            return a

# Генерируем несколько таких чисел и выбираем случайное
candidates = []
for _ in range(5):
    candidates.append(gen_fib_with_digits(16, 17))

n = random.choice(candidates)

# Проверим, что в double sqrt(5*n^2+4) или sqrt(5*n^2-4) не будет целым из-за потери точности
# Но мы не проверяем — просто используем как триггер

# Генерируем вход: 1 запрос с этим числом
print(1)
print(n)
