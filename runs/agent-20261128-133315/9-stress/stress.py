import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    
    random.seed(int(sys.argv[1]))
    
    # Генерируем N от 1 до 10^6, но для маленьких тестов ограничим, например, до 1000
    # Условие: "тесты маленькие", поэтому N <= 100 (или 200) — чтобы быстро проверять
    N = random.randint(1, 100)
    
    # Генерируем N чисел
    numbers = []
    
    # Определим, какие типы чисел генерировать:
    # - числа Фибоначчи (включая 1, 2, 3, 5, 8, ...)
    # - не числа Фибоначчи
    # - отрицательные числа (не могут быть Фибоначчи, т.к. f_n >= 1)
    # - ноль (не Фибоначчи)
    # - большие числа (до 5000 цифр), но для маленьких тестов — короткие
    # - граничные случаи: 1 (два раза), 2, 3, 5, 8, 13, ...
    
    # Сначала сгенерируем список первых ~100 чисел Фибоначчи (достаточно для маленьких тестов)
    fibs = [1, 1]
    while len(fibs) < 100:
        fibs.append(fibs[-1] + fibs[-2])
    fib_set = set(fibs)
    
    # Генерируем числа
    for _ in range(N):
        r = random.random()
        if r < 0.3:
            # Число Фибоначчи (случайное из первых 50)
            num = random.choice(fibs[:50])
        elif r < 0.6:
            # Не число Фибоначчи, но маленькое положительное
            while True:
                num = random.randint(1, 1000)
                if num not in fib_set:
                    break
        elif r < 0.75:
            # Отрицательное число
            num = -random.randint(1, 1000)
        elif r < 0.9:
            # Ноль
            num = 0
        else:
            # Случайное число с 1-5 цифрами (не обязательно Фибоначчи)
            digits = random.randint(1, 5)
            start = 10**(digits-1)
            end = 10**digits - 1
            num = random.randint(start, end)
            # Если случайно попали в Фибоначчи — не беда, это допустимо
        numbers.append(num)
    
    # Вывод
    print(N)
    for num in numbers:
        print(num)

if __name__ == "__main__":
    main()
