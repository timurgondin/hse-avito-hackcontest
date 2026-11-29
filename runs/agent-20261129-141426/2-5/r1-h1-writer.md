```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    n = 1200
    # Генерируем точки на сетке, чтобы все расстояния были различны и близки к оптимальному
    # Используем линейный конгруэнтный генератор для детерминированности
    a, c, m = 1103515245, 12345, 2**31
    x = seed
    points = []
    used = set()
    for _ in range(n):
        while True:
            x = (a * x + c) % m
            x1 = (a * x + c) % m
            x = (a * x + c) % m
            x2 = (a * x + c) % m
            # Координаты в диапазоне [-10000, 10000]
            px = (x1 % 20001) - 10000
            py = (x2 % 20001) - 10000
            if (px, py) not in used:
                used.add((px, py))
                points.append((px, py))
                break
    
    # Выводим тест
    print(n)
    for px, py in points:
        print(px, py)

if __name__ == "__main__":
    main()
```