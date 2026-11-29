```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: long prefix where max is not at window boundary
    # n = 200000, first half = 2^18-1, second half = 0
    n = 200000
    m = (1 << 18) - 1
    
    # Use seed to vary the construction slightly (still preserving the WA trigger)
    # but keep the core structure: long plateau of max values followed by zeros
    prefix_len = 100000 + (seed % 10000)  # vary slightly around 100k
    prefix_len = min(prefix_len, n - 1000)  # ensure at least 1000 zeros at end
    prefix_len = max(prefix_len, 1000)      # ensure meaningful prefix
    
    arr = [m] * prefix_len + [0] * (n - prefix_len)
    
    # Randomize a few positions to avoid trivial patterns but preserve WA mechanism
    for i in range(1, min(10, prefix_len)):
        if random.random() < 0.5:
            arr[i] = random.randint(0, m)
    
    t = 1
    print(t)
    print(n)
    print(" ".join(map(str, arr)))

if __name__ == "__main__":
    main()
```