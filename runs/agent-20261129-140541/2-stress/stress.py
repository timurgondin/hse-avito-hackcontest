import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    
    random.seed(int(sys.argv[1]))
    
    # Генерируем N от 3 до 12 (маленькие тесты)
    N = random.randint(3, 12)
    
    # Случайные координаты в диапазоне [-10, 10]
    coords = set()
    while len(coords) < N:
        x = random.randint(-10, 10)
        y = random.randint(-10, 10)
        coords.add((x, y))
    
    coords = list(coords)
    
    # Вывод
    print(N)
    for x, y in coords:
        print(x, y)

if __name__ == "__main__":
    main()