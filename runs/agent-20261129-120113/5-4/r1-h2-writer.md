```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: a1 = 2^18-1, rest zeros
    # This gives max interest = a1 for segment [1, n]
    # But if solution limits j <= i+7500, it will miss long segments
    
    # Use maximum allowed n to maximize impact
    n = 200000
    a1 = (1 << 18) - 1
    
    # Build array: first element is max value, rest are zeros
    # This ensures segment [1, n] has interest = a1 (since max = a1, and only first element contributes)
    a = [a1] + [0] * (n - 1)
    
    # Output format: t=1 test case
    t = 1
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    
    # Verify constraints
    assert len(data.encode()) <= 2 * 1024 * 1024  # well under 256 MiB
    assert len(data.split('\n')[2].split()) == n
    
    print(data.strip())

if __name__ == "__main__":
    main()
```