```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = random.randint(2, 8)
    a = [random.randint(0, (1 << 18) - 1) for _ in range(n)]
    
    # Ensure at least one pair of equal maximum elements
    if n >= 2:
        max_val = max(a)
        if a.count(max_val) < 2:
            idx = random.sample(range(n), 2)
            a[idx[0]] = a[idx[1]] = max_val
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    print(data, end='')

if __name__ == "__main__":
    main()
```