```python
import sys

def main():
    seed = int(sys.argv[1])
    # Генерируем тест по гипотезе: N=1200 вышек на прямой x=0, y=0..1199
    # Это "edge case" для бинпоиска с правой границей 2000, где оптимальный R ~ 599.5
    n = 1200
    coords = [(0, i) for i in range(n)]
    
    lines = [str(n)]
    for x, y in coords:
        lines.append(f"{x} {y}")
    
    data = "\n".join(lines) + "\n"
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```