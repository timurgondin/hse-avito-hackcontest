```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = random.randint(2, 8)
    a = [random.randint(0, 7) for _ in range(n)]
    
    # Ensure at least one pair of equal max elements in some segment
    if n >= 4:
        # Force [x, M, M, y] pattern with x,y < M
        M = random.randint(3, 7)
        x = random.randint(0, M-1)
        y = random.randint(0, M-1)
        a = [x, M, M, y] + [random.randint(0, M) for _ in range(n-4)]
        a = a[:n]
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    print(data, end='')

if __name__ == "__main__":
    main()
```