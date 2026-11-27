### Генератор 1
```python
import random, sys
random.seed(int(sys.argv[1]))

def solve_correct(K1, M, K2, P2, N2):
    # Известный этаж в общей последовательности этажей
    F = (P2 - 1) * M + N2

    # Этаж не может существовать в таком доме
    if N2 > M:
        return (-1, -1)

    possible_p = set()
    possible_n = set()

    def check(x):
        # Номер этажа квартиры K1 в общей последовательности
        floor = (K1 - 1) // x

        # Переводим общий номер этажа в подъезд и этаж
        p1 = floor // M + 1
        n1 = floor % M + 1

        possible_p.add(p1)
        possible_n.add(n1)

    if F == 1:
        # Перед первым этажом нет предыдущих этажей.
        # Поэтому x может быть любым числом >= K2.
        # Достаточно проверить значения до max(K1, K2).
        for x in range(K2, max(K1, K2) + 1):
            check(x)
    else:
        # i — позиция квартиры K2 внутри известного этажа
        for i in range(1, K2):
            numerator = K2 - i

            # Проверяем, получается ли целое количество квартир на этаже
            if numerator % (F - 1) != 0:
                continue

            x = numerator // (F - 1)

            # Квартира должна помещаться на этом этаже
            if i > x:
                continue

            check(x)

    # Ни одного подходящего варианта — противоречивые данные
    if not possible_p:
        return (-1, -1)

    # Определяем, какие значения известны однозначно
    p1 = list(possible_p)[0] if len(possible_p) == 1 else 0
    n1 = list(possible_n)[0] if len(possible_n) == 1 else 0

    return (p1, n1)

def solve_wrong(K1, M, K2, P2, N2):
    g_N2 = M * (P2 - 1) + N2
    Ps, Ns = set(), set()
    for a in range(1, 10**6 + 1):
        if (K2 + a - 1) // a == g_N2:
            z_g_N1 = (K1 + (a - 1)) // a - 1
            Ps.add(z_g_N1 // M + 1)
            Ns.add(z_g_N1 % M + 1)
    if Ps:
        p1 = list(Ps)[0] if len(Ps) == 1 else 0
        n1 = list(Ns)[0] if len(Ns) == 1 else 0
        return (p1, n1)
    else:
        return (-1, -1)

# Ищем контрпример на маленьких входах
for _ in range(100000):
    # Ограничиваем диапазон, чтобы уложиться в лимиты и быстро найти контрпример
    K1 = random.randint(1, 100)
    M = random.randint(1, 20)
    K2 = random.randint(1, 100)
    P2 = random.randint(1, 10)
    N2 = random.randint(1, M + 5)  # Добавляем шанс на N2 > M
    
    # Пропускаем заведомо большие входы
    if K1 > 100 or M > 20 or K2 > 100 or P2 > 10 or N2 > 25:
        continue
    
    try:
        res_correct = solve_correct(K1, M, K2, P2, N2)
        res_wrong = solve_wrong(K1, M, K2, P2, N2)
        
        if res_correct != res_wrong:
            print(K1, M, K2, P2, N2)
            sys.exit(0)
    except:
        continue

# Если не нашли — выводим случайный тест
K1 = random.randint(1, 100)
M = random.randint(1, 20)
K2 = random.randint(1, 100)
P2 = random.randint(1, 10)
N2 = random.randint(1, M)
print(K1, M, K2, P2, N2)
```