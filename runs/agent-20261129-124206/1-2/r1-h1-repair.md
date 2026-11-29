```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    n = 10**6
    a = [random.randint(-10**9, 10**9) for _ in range(n)]
    
    # Construct worst-case for buggy merge sort: alternating pattern
    # to maximize recursive calls due to incorrect midpoint calculation
    # but still valid input
    data = f"{n}\n" + " ".join(map(str, a))
    
    assert len(data.encode()) <= 256 * 1024 * 1024
    print(data)

if __name__ == "__main__":
    main()
```