```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 200000
    a = [n - i for i in range(n)]
    data = f"1\n{n}\n{' '.join(map(str, a))}"
    assert len(data.encode()) <= 2 * 1024 * 1024
    print(data)

if __name__ == "__main__":
    main()
```