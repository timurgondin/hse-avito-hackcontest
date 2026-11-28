import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    
    random.seed(int(sys.argv[1]))
    
    # Генерируем два числа A и B в диапазоне [1, 10^9]
    # Делаем разнообразные тесты:
    # - минимальные значения (1, 1)
    # - граничные (10^9, 10^9), (10^9, 1), (1, 10^9)
    # - равные числа
    # - простые числа
    # - числа с общим делителем > 1
    # - взаимно простые
    # - одно число делится на другое
    
    # Выбираем тип теста
    test_type = random.choice([
        'min',           # (1, 1)
        'max',           # (10^9, 10^9)
        'max_diff',      # (10^9, 1) или (1, 10^9)
        'equal',         # (x, x), x случайное
        'divisible',     # (k*x, x), k>=2, x>=1
        'coprime',       # взаимно простые
        'gcd_small',     # общий делитель 2, 3, 5 и т.д.
        'random',        # полностью случайные
    ])
    
    if test_type == 'min':
        a, b = 1, 1
    elif test_type == 'max':
        a, b = 10**9, 10**9
    elif test_type == 'max_diff':
        if random.random() < 0.5:
            a, b = 10**9, 1
        else:
            a, b = 1, 10**9
    elif test_type == 'equal':
        a = random.randint(1, 10**9)
        b = a
    elif test_type == 'divisible':
        # Генерируем x и k: b = k * x, a = b (или наоборот)
        x = random.randint(1, 10**8)  # чтобы k*x <= 10^9 при k>=2
        k = random.randint(2, 10**9 // x)
        a = k * x
        b = x
    elif test_type == 'coprime':
        # Генерируем два взаимно простых числа: например, последовательные числа
        x = random.randint(1, 10**9 - 1)
        a, b = x, x + 1
        # Убедимся, что оба <= 10^9
        if a > 10**9 or b > 10**9:
            a, b = 1, 2
    elif test_type == 'gcd_small':
        # Генерируем числа с заданным НОД = d (например, d=2,3,5)
        d = random.choice([2, 3, 5, 7, 11])
        # Генерируем взаимно простые m, n, затем a = d*m, b = d*n
        # Для простоты: m и n — случайные числа, но проверим НОД(m,n)=1
        for _ in range(100):
            m = random.randint(1, 10**9 // d)
            n = random.randint(1, 10**9 // d)
            if __import__('math').gcd(m, n) == 1:
                a, b = d * m, d * n
                break
        else:
            # Fallback
            a, b = d, d * 2
    else:  # 'random'
        a = random.randint(1, 10**9)
        b = random.randint(1, 10**9)
    
    # Выводим тест: A на первой строке, B на второй
    print(a)
    print(b)

if __name__ == '__main__':
    main()
