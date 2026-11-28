import sys
import random
import math

def main():
    if len(sys.argv) != 2:
        print("Usage: python gen.py <seed>", file=sys.stderr)
        sys.exit(1)
    
    random.seed(int(sys.argv[1]))
    
    # Генерируем N от 1 до 90000 — но для маленьких тестов ограничимся, скажем, 1..100
    if random.random() < 0.3:
        N = 1
    elif random.random() < 0.5:
        N = random.randint(1, 10)
    elif random.random() < 0.7:
        N = random.randint(10, 50)
    elif random.random() < 0.85:
        N = random.randint(50, 100)
    else:
        N = random.randint(100, min(90000, 1000))
    
    px = random.randint(-10**4, 10**4)
    py = random.randint(-10**4, 10**4)
    
    poly_type = random.choice(['convex', 'concave', 'degenerate_edge', 'single_point', 'collinear'])
    
    if poly_type == 'single_point':
        x = random.randint(-1000, 1000)
        y = random.randint(-1000, 1000)
        vertices = [(x, y)] * N
    elif poly_type == 'collinear':
        x0 = random.randint(-1000, 1000)
        y0 = random.randint(-1000, 1000)
        dx = random.choice([-1, 0, 1])
        dy = random.choice([-1, 0, 1])
        if dx == 0 and dy == 0:
            dx = 1
        vertices = [(x0 + i * dx, y0 + i * dy) for i in range(N)]
    elif poly_type == 'degenerate_edge':
        if N >= 2:
            base = [(random.randint(-500, 500), random.randint(-500, 500)) for _ in range(N-1)]
            pos = random.randint(0, len(base)-1)
            base.insert(pos, base[pos])
            vertices = base
        else:
            # N == 1: нельзя вставить дубликат, генерируем одну вершину
            x = random.randint(-500, 500)
            y = random.randint(-500, 500)
            vertices = [(x, y)]
    else:
        if poly_type == 'convex':
            cx = random.randint(-500, 500)
            cy = random.randint(-500, 500)
            angles = sorted([random.random() * 2 * math.pi for _ in range(N)])
            radii = [random.randint(100, 1000) for _ in range(N)]
            vertices = []
            for a, r in zip(angles, radii):
                vertices.append((int(cx + r * math.cos(a)), int(cy + r * math.sin(a))))
        else:  # concave
            if N >= 3:
                points = [(random.randint(-500, 500), random.randint(-500, 500)) for _ in range(N)]
                cx = sum(p[0] for p in points) / N
                cy = sum(p[1] for p in points) / N
                points.sort(key=lambda p: math.atan2(p[1] - cy, p[0] - cx))
                vertices = points
            else:
                # Для N=1 или N=2 генерируем "вырожденный" многоугольник как collinear
                x0 = random.randint(-1000, 1000)
                y0 = random.randint(-1000, 1000)
                dx = random.choice([-1, 0, 1])
                dy = random.choice([-1, 0, 1])
                if dx == 0 and dy == 0:
                    dx = 1
                vertices = [(x0 + i * dx, y0 + i * dy) for i in range(N)]
    
    # Убедимся, что координаты в диапазоне [-10^4, 10^4]
    vertices = [(max(-10**4, min(10**4, x)), max(-10**4, min(10**4, y))) for x, y in vertices]
    
    # Вывод
    print(N, px, py)
    for x, y in vertices:
        print(x, y)

if __name__ == "__main__":
    main()
