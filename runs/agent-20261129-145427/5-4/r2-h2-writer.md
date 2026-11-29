```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for hypothesis 2: a[1] = 0, a[2..n] = 2^18-1, n=200000
    # This creates a case where the maximum interest is achieved on a long segment [1, n]
    # but a fixed window approach (e.g., only checking segments of length <= 7500) will miss it
    
    n = 200000
    m = (1 << 18) - 1  # 262143
    
    # Build array: first element 0, rest all m
    a = [0] + [m] * (n - 1)
    
    # Output format: t=1 test case
    print(1)
    print(n)
    print(" ".join(map(str, a)))

if __name__ == "__main__":
    main()
```