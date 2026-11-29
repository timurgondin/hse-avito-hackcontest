```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    n = 1200
    # Генерируем n точек в квадрате [0, 1] × [0, 1]
    # Для worst-case по гипотезе: все точки в малом квадрате, чтобы при R >= 0.5
    # расстояние между любыми двумя вышками < 2R, и граф остаётся полным
    points = []
    for i in range(n):
        x = random.random()  # [0, 1)
        y = random.random()
        points.append((x, y))
    
    # Формируем выходной тест
    data = f"{n}\n"
    for x, y in points:
        data += f"{x:.15f} {y:.15f}\n"
    
    # Проверка размера (в байтах)
    assert len(data.encode()) <= 256 * 1024 * 1024, "Output too large"
    
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```