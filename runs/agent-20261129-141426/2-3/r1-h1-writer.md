```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Генерируем вход, соответствующий гипотезе: 4 точки в виде квадрата
    # При R = sqrt(2)/2 ≈ 0.70710678118 граф состоит из двух независимых рёбер
    # Но неправильный DFS может неправильно раскрасить или сохранить мусор
    
    # Формируем вход по образцу из условия
    n = 4
    coords = [(0, 0), (0, 1), (1, 0), (1, 1)]
    
    # Перемешиваем точки случайным образом (но сохраняем структуру)
    indices = list(range(n))
    random.shuffle(indices)
    coords = [coords[i] for i in indices]
    
    # Формируем выходные данные
    lines = [str(n)]
    for x, y in coords:
        lines.append(f"{x} {y}")
    
    data = "\n".join(lines) + "\n"
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```