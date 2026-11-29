```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Генерируем вход, где две точки максимально удалены, а третья на границе
    # Следуем construction из гипотезы: точки (0,0), (10000,10000), (0,10000)
    # Добавим еще точки для соответствия N >= 3 и N <= 1200
    n = 3 + (seed % 5)  # от 3 до 7 точек
    
    points = [(0, 0), (10000, 10000), (0, 10000)]
    
    # Добавим случайные точки в диапазоне [-10000, 10000]
    for _ in range(n - 3):
        x = random.randint(-10000, 10000)
        y = random.randint(-10000, 10000)
        points.append((x, y))
    
    # Выводим тест
    print(n)
    for x, y in points:
        print(x, y)

if __name__ == "__main__":
    main()
```