```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # construction: 3 вышки, минимальное расстояние = 2, R = 1
    # (0,0), (2,0), (x,y) — третья точка далеко, чтобы не влиять
    # seed определяет смещение третьей точки и возможные вариации
    x3 = random.randint(50, 100)
    y3 = random.randint(50, 100)
    
    # Всегда используем фиксированные первые две точки для trigger-эффекта
    points = [(0, 0), (2, 0), (x3, y3)]
    
    n = 3
    print(n)
    for x, y in points:
        print(x, y)

if __name__ == "__main__":
    main()
```