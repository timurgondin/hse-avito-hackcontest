### Генератор 1
```python
import random, sys
import time

random.seed(int(sys.argv[1]))

def correct_fib_set(max_digits=5000):
    fibs = set()
    a, b = 1, 1
    while len(str(a)) <= max_digits:
        fibs.add(a)
        a, b = b, a + b
    return fibs

def generate_small_test():
    # Генерируем небольшие числа (до 1000 цифр), чтобы уложиться в ограничения
    # и гарантировать, что оба решения будут работать корректно по времени
    n = random.randint(1, 100)
    numbers = []
    for _ in range(n):
        # Генерируем случайное число с 1..1000 цифрами
        digits = random.randint(1, 1000)
        if digits == 1:
            num = random.randint(0, 9)
        else:
            num = random.randint(10**(digits-1), 10**digits - 1)
        numbers.append(num)
    return n, numbers

# Ограничиваем время поиска контрпримера
t0 = time.time()
best = None

while time.time() - t0 < 1.5:
    n, numbers = generate_small_test()
    
    # Правильное решение (упрощенное для проверки)
    fib_set = correct_fib_set()
    correct_ans = []
    for x in numbers:
        correct_ans.append('Yes' if x in fib_set else 'No')
    
    # Неправильное решение (имитация логики)
    # В неправильном решении используется хеш-таблица по модулю 100000
    # Поэтому проверяем: если x % mod в a[x % mod], то "Yes", иначе "No"
    # Но в неправильном решении a[f2 % mod] содержит только числа f2, которые были сгенерированы
    # до 10**5001, но проверка "x in a[x % mod]" — это проверка вхождения в список, а не в множество
    # и при этом числа в списке хранятся как большие целые числа, но проверка "x in list" — линейная
    # Однако ключевая ошибка: неправильное решение проверяет только по модулю, поэтому
    # оно выдаст "Yes" для любого x, у которого x % mod совпадает с каким-то fib % mod,
    # даже если само x не является числом Фибоначчи.
    
    # Имитируем неправильное решение:
    mod = 100000
    # Генерируем все числа Фибоначчи, которые <= 10**5001 (но на практике до 10**5001 — это ~20800 чисел)
    # Но для маленьких чисел достаточно сгенерировать все fibs <= max(numbers) * 10
    max_val = max(numbers) * 10 if numbers else 10
    fibs_mod = set()
    a_fib, b_fib = 1, 1
    while a_fib <= max_val:
        fibs_mod.add(a_fib % mod)
        a_fib, b_fib = b_fib, a_fib + b_fib
    
    wrong_ans = []
    for x in numbers:
        if x % mod in fibs_mod:
            wrong_ans.append('Yes')
        else:
            wrong_ans.append('No')
    
    if correct_ans != wrong_ans:
        # Нашли контрпример
        best = (n, numbers)
        break

if best is None:
    # Если не нашли за время — генерируем простой тест с известным контрпримером
    # Например, число 4 — не Фибоначчи, но 4 % 100000 = 4, и 4 % 100000 может совпасть с каким-то fib % mod
    # Проверим: какие fib % 100000 = 4?
    # f0=1, f1=1, f2=2, f3=3, f4=5, f5=8, f6=13, f7=21, f8=34, f9=55, f10=89, f11=144, f12=233, f13=377, f14=610, f15=987, ...
    # 4 не встречается в начале, но может появиться позже.
    # Известно, что последовательность Фибоначчи по модулю m периодична (период Пизано).
    # Для m=100000 период ~150000.
    # Найдём первое число Фибоначчи, дающее остаток 4 при делении на 100000.
    # Но проще: возьмём число, которое заведомо не является Фибоначчи, но совпадает по модулю с каким-то fib.
    # Например, 100004 — не Фибоначчи (слишком большое), но 100004 % 100000 = 4.
    # Проверим, есть ли fib ≡ 4 (mod 100000).
    # Генерируем fibs % mod пока не найдём 4.
    mod = 100000
    a_fib, b_fib = 1, 1
    fib_mods = set()
    for _ in range(200000):  # достаточно для нахождения остатка
        fib_mods.add(a_fib % mod)
        a_fib, b_fib = b_fib, a_fib + b_fib
    # Ищем число, не являющееся Фибоначчи, но с остатком в fib_mods
    for candidate in range(2, 200000):
        if candidate not in correct_fib_set(6) and candidate % mod in fib_mods:
            best = (1, [candidate])
            break

# Выводим тест
n, numbers = best
print(n)
for x in numbers:
    print(x)
```