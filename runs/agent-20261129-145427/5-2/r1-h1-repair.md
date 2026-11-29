```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = 200000
    a = list(range(n, 0, -1))
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}"
    assert len(data.encode()) <= 256 * 1024 * 1024
    print(data)

if __name__ == "__main__":
    main()
```