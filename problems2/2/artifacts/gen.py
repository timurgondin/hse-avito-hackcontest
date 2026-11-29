import sys
import random

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    random.seed(int(sys.argv[1]))
    
    # Генерируем N от 3 до 1200 (включительно)
    N = random.randint(3, 1200)
    
    # Случайные точки: координаты от -10^4 до 10^4
    points = set()
    while len(points) < N:
        x = random.randint(-10000, 10000)
        y = random.randint(-10000, 10000)
        points.add((x, y))
    points = list(points)
    
    # Вывод
    print(N)
    for (x, y) in points:
        print(x, y)

if __name__ == "__main__":
    main()
