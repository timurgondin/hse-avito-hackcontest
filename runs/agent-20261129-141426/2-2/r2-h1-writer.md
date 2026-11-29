```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    # Генератор для гипотезы: 3 точки, образующие прямоугольный треугольник с катетами ~20000
    # Оптимальная мощность = (20000 / sqrt(2)) ≈ 14142.1356, что > 2000 (ошибка в бинпоиске с right=2000)
    # Меняем масштаб и смещение по seed для разнообразия
    base = 20000
    offset = (seed % 10000) * 2  # смещение координат
    # Точки: (0,0), (0, base), (base, 0)
    x1, y1 = offset, offset
    x2, y2 = offset, offset + base
    x3, y3 = offset + base, offset
    
    n = 3
    data = f"{n}\n{x1} {y1}\n{x2} {y2}\n{x3} {y3}\n"
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```