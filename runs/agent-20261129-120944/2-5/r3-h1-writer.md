```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 1200
    coords = []
    for i in range(n):
        x = (i * 17 + (seed % 1000)) % 20001 - 10000
        y = (i * 31 + (seed // 1000) % 1000) % 20001 - 10000
        coords.append((x, y))
    
    data = f"{n}\n"
    for x, y in coords:
        data += f"{x} {y}\n"
    
    assert len(data.encode()) <= 256 * 1024 * 1024
    print(data, end='')

if __name__ == '__main__':
    main()
```