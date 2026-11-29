```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 100000
    w = l = 10000
    # Генерируем блоки с уникальными z1 и z2: z1 = 2*i, z2 = 2*i+1
    # Блоки 1x1, расположены вдоль диагонали, чтобы площадь пересечения была 1
    blocks = []
    for i in range(n):
        x1 = i % w
        y1 = (i // w) % l
        z1 = 2 * i
        x2 = x1 + 1
        y2 = y1 + 1
        z2 = z1 + 1
        blocks.append((x1, y1, z1, x2, y2, z2))
    
    data = f"{n} {w} {l}\n"
    for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
        data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"
    
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```