```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = random.randint(2, 8)
    a = [random.randint(0, (1 << 18) - 1) for _ in range(n)]
    
    # Ensure at least two equal maximums with non-adjacent positions
    if n >= 3:
        max_val = random.randint(1, (1 << 18) - 1)
        pos1 = random.randint(0, n-2)
        pos2 = random.randint(pos1+2, n-1)
        a[pos1] = max_val
        a[pos2] = max_val
        for i in range(n):
            if i != pos1 and i != pos2:
                a[i] = random.randint(0, max_val - 1) if max_val > 0 else 0
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    print(data, end='')

if __name__ == "__main__":
    main()
```