```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction: strictly decreasing array of length 200000
    n = 200000
    a = list(range(n, 0, -1))
    
    # Format output
    data = f"1\n{n}\n{' '.join(map(str, a))}\n"
    assert len(data.encode()) <= 2 * 1024 * 1024  # 2 MiB limit
    print(data, end='')

if __name__ == '__main__':
    main()
```