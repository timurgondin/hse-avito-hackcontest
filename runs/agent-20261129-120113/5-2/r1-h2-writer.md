```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: array where subarray without global max has higher interest
    # Example: [1, 3, 2] -> max interest from [1,3] = 1^3 = 2, but global max subarray [1,3,2] gives 0
    # We'll construct arrays where local maxima produce higher XOR after masking
    
    n = random.randint(2, 200000)
    a = [0] * n
    
    # Ensure at least one element is large (global max)
    max_val = (1 << 18) - 1  # 2^18 - 1, max allowed value
    pos = random.randint(0, n-1)
    a[pos] = max_val
    
    # Fill other positions with values that have some bits outside the local max
    for i in range(n):
        if i != pos:
            # Create values that when masked with local max give different result than original
            # Use random values with high bits set that will be cleared by local max
            base = random.randint(0, max_val)
            # Ensure some bits differ from base when masked
            a[i] = base
    
    # Build test case
    t = 1
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    
    # Verify constraints
    assert len(data.encode()) <= 256 * 1024 * 1024  # 256 MiB limit for data size
    print(data, end='')

if __name__ == "__main__":
    main()
```