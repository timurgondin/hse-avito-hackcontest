```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = random.randint(2, 8)
    a = [random.randint(0, (1 << 18) - 1) for _ in range(n)]
    
    # Ensure at least two equal maximums in some subarray of length >=2
    if n >= 3:
        i = random.randint(0, n-2)
        mx = random.randint(0, (1 << 18) - 1)
        a[i] = mx
        a[i+1] = mx
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    print(data, end='')

if __name__ == "__main__":
    main()
```