```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # construction: точки на одной прямой с равными интервалами
    # n = 3, точки (0,0), (0,1), (0,2) — оптимальная мощность = 1
    # при неправильном бинпоиске (right=2000) и фиксации цветов от предыдущего шага
    # может быть выведена неправильная раскраска для финального R
    
    n = 3
    points = [(0, 0), (0, 1), (0, 2)]
    
    # Вывод в требуемом формате
    print(n)
    for x, y in points:
        print(x, y)

if __name__ == "__main__":
    main()
```