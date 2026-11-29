```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Генерируем тест, где все блоки лежат ниже одного верхнего блока,
    # и при выборе i = z1 + 0.5 этого верхнего блока, все z2 других блоков <= i
    # Но так как z2 >= z1 + 1 для целых координат, то для верхнего блока z2_upper >= z1_upper + 1
    # и для других блоков z2 <= z1_upper + 0.5 => z2 <= z1_upper (т.к. целые)
    # => z2 <= z1_upper < z1_upper + 0.5 = i
    # => z2 < i для всех других блоков, но z2_upper > i (так как z2_upper >= z1_upper + 1 > z1_upper + 0.5)
    
    # Построим:
    # - один верхний блок с z1=1, z2=2 (i=1.5)
    # - несколько блоков с z2 <= 1 (например, z1=0, z2=1)
    
    n = random.randint(2, 5)
    W = random.randint(5, 10)
    L = random.randint(5, 10)
    
    blocks = []
    
    # Верхний блок
    x1 = random.randint(0, W//2)
    y1 = random.randint(0, L//2)
    z1 = 1
    z2 = 2
    x2 = x1 + random.randint(1, W - x1)
    y2 = y1 + random.randint(1, L - y1)
    blocks.append((x1, y1, z1, x2, y2, z2))
    
    # Остальные блоки ниже
    for i in range(n-1):
        x1 = random.randint(0, W-1)
        y1 = random.randint(0, L-1)
        x2 = x1 + random.randint(1, min(3, W - x1))
        y2 = y1 + random.randint(1, min(3, L - y1))
        z1 = 0
        z2 = 1
        blocks.append((x1, y1, z1, x2, y2, z2))
    
    # Вывод
    lines = [f"{n} {W} {L}"]
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        lines.append(f"{x1} {y1} {z1} {x2} {y2} {z2}")
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```