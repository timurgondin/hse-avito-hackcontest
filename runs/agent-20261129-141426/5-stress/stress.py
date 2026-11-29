import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Генерируем 1 тест
    t = random.randint(1, min(10, 10000 // max(1, seed % 1000)))  # небольшое t
    print(t)
    
    for _ in range(t):
        # Генерируем n от 2 до 8 (маленькие тесты)
        n = random.randint(2, 8)
        # Иногда делаем n=2 или n=3 для простых случаев
        if seed % 7 == 0:
            n = 2
        elif seed % 5 == 0:
            n = 3
        
        # Генерируем массив
        # Случайные числа от 0 до 2^18-1, но чаще маленькие
        if seed % 3 == 0:
            # Случайные числа от 0 до 15
            a = [random.randint(0, 15) for _ in range(n)]
        elif seed % 5 == 0:
            # Случайные числа от 0 до 255
            a = [random.randint(0, 255) for _ in range(n)]
        else:
            # Случайные числа от 0 до 2^18-1
            a = [random.randint(0, (1 << 18) - 1) for _ in range(n)]
        
        # Иногда добавляем особые случаи
        if seed % 11 == 0:
            # Все элементы равны
            val = random.randint(0, 100)
            a = [val] * n
        elif seed % 13 == 0:
            # Возрастающая последовательность
            start = random.randint(0, 10)
            a = list(range(start, start + n))
        elif seed % 17 == 0:
            # С чередующимися значениями
            a = [random.randint(0, 10), random.randint(0, 10)] * ((n + 1) // 2)
            a = a[:n]
        
        print(n)
        print(" ".join(map(str, a)))

if __name__ == "__main__":
    main()