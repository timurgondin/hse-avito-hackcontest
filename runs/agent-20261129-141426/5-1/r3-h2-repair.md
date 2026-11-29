```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 200000
    a = [str(n - 1 - i) for i in range(n)]
    data = f"1\n{n}\n{' '.join(a)}\n"
    assert len(data.encode()) <= 2 * 1024 * 1024
    print(data, end='')

if __name__ == '__main__':
    main()
```