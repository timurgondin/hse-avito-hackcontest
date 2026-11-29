import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    seed = int(sys.argv[1])
    random.seed(seed)

    # Генерируем N от 3 до 8 (маленькие тесты)
    N = random.randint(3, 8)

    # Случайные точки с координатами в [-10, 10]
    points = set()
    while len(points) < N:
        x = random.randint(-10, 10)
        y = random.randint(-10, 10)
        points.add((x, y))
    points = list(points)

    # Вывод
    print(N)
    for x, y in points:
        print(x, y)

if __name__ == '__main__':
    main()