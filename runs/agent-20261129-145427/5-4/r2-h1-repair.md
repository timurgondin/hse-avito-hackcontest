```python
import sys

def main():
    seed = int(sys.argv[1])
    import random
    random.seed(seed)
    
    t = 1
    n = 200000
    a = [0] * n
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    assert len(data.encode()) <= 256 * 1024 * 1024
    print(data, end='')

if __name__ == "__main__":
    main()
```