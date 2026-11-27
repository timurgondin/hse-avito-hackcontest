import sys
import random

def main():
    if len(sys.argv) != 2:
        sys.exit("Usage: python gen.py <seed>")
    
    random.seed(int(sys.argv[1]))
    
    # Генерируем случайные параметры независимо
    # Генерируем N от 1 до 100
    N = random.randint(1, 100)
    
    # Генерируем M от 1 до 10000
    M = random.randint(1, 10000)
    
    # Генерируем массы: натуральные числа от 1 до 100
    masses = [random.randint(1, 100) for _ in range(N)]
    
    # Генерируем стоимости: натуральные числа от 1 до 100
    costs = [random.randint(1, 100) for _ in range(N)]
    
    # Вывод
    print(N, M)
    print(" ".join(map(str, masses)))
    print(" ".join(map(str, costs)))

if __name__ == "__main__":
    main()
