```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = 200000
    a = [random.randint(0, (1 << 18) - 1) for _ in range(n)]
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    assert len(data.encode()) <= 256 * 1024 * 1024
    print(data, end='')

if __name__ == "__main__":
    main()
```