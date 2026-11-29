```python
import sys

def main():
    seed = int(sys.argv[1])
    # Генерируем тест по гипотезе: N=1200, вышки на прямой x=0, y=0..1199
    n = 1200
    points = [(0, i) for i in range(n)]
    
    # Формируем выходной тест
    lines = [str(n)]
    for x, y in points:
        lines.append(f"{x} {y}")
    data = "\n".join(lines) + "\n"
    
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```