```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 200000
    a = [i for i in range(n)]
    t = 1
    data = f"{t}\n{n}\n" + " ".join(map(str, a)) + "\n"
    assert len(data.encode()) <= 2 * 1024 * 1024
    print(data, end='')

if __name__ == '__main__':
    main()
```