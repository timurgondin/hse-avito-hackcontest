### Генератор 1
```python
import random
import sys

random.seed(int(sys.argv[1]))

# Гипотеза: решение использует хэш-таблицу по модулю 100000 и сравнивает только по остатку,
# поэтому ищем два разных числа x != y, таких что x % 100000 == y % 100000 и одно из них — число Фибоначчи, другое — нет.

MOD = 100000

# Генерируем несколько чисел Фибоначчи и сохраняем их остатки
fib_mods = {}
f0, f1 = 1, 1
fib_set = {1}
fib_list = [1, 1]
for _ in range(25000):  # достаточно, чтобы получить числа до ~5000 цифр (F_n ~ phi^n, n ~ 25000)
    f0, f1 = f1, f0 + f1
    fib_list.append(f1)
    fib_set.add(f1)
    r = f1 % MOD
    if r not in fib_mods:
        fib_mods[r] = []
    fib_mods[r].append(f1)

# Ищем коллизию: остаток r, у которого есть хотя бы одно число Фибоначчи и хотя бы одно не-Фибоначчи
# Генерируем случайные числа с заданным остатком r и проверяем, не являются ли они Фибоначчи

# Сначала найдём подходящий остаток r
candidate_r = None
for r, fibs in fib_mods.items():
    # Проверим, есть ли не-Фибоначчи с таким остатком
    # Генерируем случайные числа с этим остатком и проверим
    found_non_fib = False
    for _ in range(1000):
        # Генерируем случайное число с остатком r по MOD
        # Сначала случайное количество цифр от 1 до 5000
        num_digits = random.randint(1, 5000)
        # Генерируем случайное число с этим числом цифр и остатком r
        base = 10 ** (num_digits - 1) if num_digits > 1 else 0
        # Найдём ближайшее число >= base с остатком r
        candidate = base + ((r - base % MOD) % MOD)
        # Добавим случайное кратное MOD
        candidate += random.randint(0, 1000) * MOD
        # Проверим, не является ли оно Фибоначчи
        # Для проверки: число Фибоначчи iff 5*x^2 + 4 или 5*x^2 - 4 — полный квадрат
        # Но для больших чисел это медленно; используем предварительную проверку по множеству fib_set
        if candidate > fib_list[-1]:
            # Проверим приближённо: если candidate не в fib_set и > max(fib_list), то почти наверняка не Фибоначчи
            # Но для надёжности проверим через свойство
            # Для чисел > 10^1000000 проверка через квадрат будет медленной, но у нас числа до 5000 цифр
            # Используем быструю проверку: бинарный поиск в fib_list (но fib_list хранит только первые ~25000 чисел)
            # Лучше: проверим через свойство, но только для чисел <= 10^10000
            if candidate <= 10**10000:
                # Проверка через квадрат
                def is_perfect_square(n):
                    if n < 0:
                        return False
                    root = int(n**0.5)
                    return root * root == n or (root + 1) * (root + 1) == n
                five_cand = 5 * candidate * candidate
                if is_perfect_square(five_cand + 4) or is_perfect_square(five_cand - 4):
                    continue  # это Фибоначчи
            # Если дошли сюда — не Фибоначчи
            candidate_non_fib = candidate
            found_non_fib = True
            break
        else:
            if candidate not in fib_set:
                candidate_non_fib = candidate
                found_non_fib = True
                break
    if found_non_fib:
        candidate_r = r
        break

if candidate_r is None:
    # Если не нашли, используем фиктивный тест (но это маловероятно)
    print(1)
    print(1)
    sys.exit(0)

# Теперь строим тест: одно число — число Фибоначчи с остатком candidate_r, другое — не Фибоначчи с тем же остатком
fib_with_r = fib_mods[candidate_r][0]
# Найдём не-Фибоначчи с тем же остатком
non_fib_with_r = None
for _ in range(10000):
    num_digits = random.randint(1, 5000)
    base = 10 ** (num_digits - 1) if num_digits > 1 else 0
    candidate = base + ((candidate_r - base % MOD) % MOD)
    candidate += random.randint(0, 10000) * MOD
    if candidate not in fib_set:
        non_fib_with_r = candidate
        break

if non_fib_with_r is None:
    # Фолбэк: просто используем 1 и 100001 (1 — Фибоначчи, 100001 % 100000 = 1, но 100001 не Фибоначчи)
    fib_with_r = 1
    non_fib_with_r = 100001

# Генерируем тест: N=2, числа fib_with_r и non_fib_with_r
print(2)
print(fib_with_r)
print(non_fib_with_r)
```