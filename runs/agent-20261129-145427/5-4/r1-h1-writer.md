```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: array where a[0]=0, rest are (2^18-1)
    # This makes the maximum interest on the full segment [0, n-1]
    # but a buggy solution with window limit 7500 may miss it for large n
    
    n = 200000
    m = (1 << 18) - 1
    
    # Build array: first element 0, rest m
    a = [0] + [m] * (n - 1)
    
    # Randomize slightly to avoid trivial patterns (but keep the key property)
    # Keep first element 0, keep last element m, shuffle middle
    middle = a[1:-1]
    random.shuffle(middle)
    a = [0] + middle + [m]
    
    t = 1
    print(t)
    print(n)
    print(" ".join(map(str, a)))

if __name__ == "__main__":
    main()
```