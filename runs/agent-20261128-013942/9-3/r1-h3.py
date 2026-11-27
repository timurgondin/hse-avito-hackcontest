import random, sys, time

random.seed(int(sys.argv[1]))

# Генерируем число с ровно 5000 цифрами, которое меньше, чем минимальное Фибоначчи с 5000 цифрами
# Сначала найдём минимальное Фибоначчи с ≥5000 цифр
def fib_with_digits(d):
    a, b = 1, 1
    idx = 1
    while True:
        if len(str(a)) >= d:
            return a, idx
        a, b = b, a + b
        idx += 1

fib_min, _ = fib_with_digits(5000)
fib_min_str = str(fib_min)

# Строим число с 5000 цифрами, которое меньше fib_min
# Например, уменьшим последнюю цифру на 1, если не 0, иначе borrow
# Но проще: возьмём 10^4999 (минимальное 5000-значное число) — оно точно < fib_min
candidate = 10**4999

# Проверим: действительно ли candidate < fib_min
assert len(str(candidate)) == 5000
assert candidate < fib_min

# Генерируем тест: одно число — candidate
n = 1
print(n)
print(candidate)
