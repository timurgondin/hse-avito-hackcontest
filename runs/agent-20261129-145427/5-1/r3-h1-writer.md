```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = random.randint(3, 8)
    mx = random.randint(1, 10)
    x = random.randint(0, mx - 1)
    
    pos1 = random.randint(0, n - 2)
    pos2 = pos1 + 1
    while pos2 < n:
        arr = [random.randint(0, mx) for _ in range(n)]
        arr[pos1] = mx
        arr[pos2] = mx
        if all(0 <= a < 2**18 for a in arr) and len(arr) >= 2:
            break
        pos2 += 1
    else:
        arr = [mx, x, mx]
    
    data = f"{t}\n{n}\n{' '.join(map(str, arr))}\n"
    print(data, end='')

if __name__ == "__main__":
    main()
```