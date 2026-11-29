```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 200000
    x = (seed % (2**18 - 1)) + 1
    a = [x] * n
    t = 1
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    assert len(data.encode()) <= 256 * 1024 * 1024
    print(data, end='')

if __name__ == '__main__':
    main()
```