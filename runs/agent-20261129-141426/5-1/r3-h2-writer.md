```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 200000
    a = [n - 1 - i for i in range(n)]
    t = 1
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```