```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = 200000
    a = [0] * n
    
    # Construction for WA hypothesis: array where max interest is achieved on segment
    # with multiple maxima, and a[k] <= current ans when processed, but segment gives higher value
    # Use pattern: [3, 1, 2] scaled up to large n with repeated pattern
    
    # Build array with repeating pattern [3, 1, 2] to create many segments with high interest
    for i in range(n):
        a[i] = [3, 1, 2][i % 3]
    
    # Ensure n is multiple of 3 for clean pattern
    n = (n // 3) * 3
    a = a[:n]
    
    # Build input data
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    
    # Verify size constraint (256 MiB = 268435456 bytes, but we're tiny)
    assert len(data.encode()) <= 268435456
    
    print(data, end='')

if __name__ == "__main__":
    main()
```