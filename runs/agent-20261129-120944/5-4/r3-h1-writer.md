```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: a1 = 2^18 - 1, a2 = ... = an = 0, n >= 7502
    # To ensure the hypothesis trigger, we need n > 7500
    n = 7502 + random.randint(0, 100)  # random n in [7502, 7602]
    
    # Build array: first element is 2^18-1, rest are zeros
    a = [(1 << 18) - 1] + [0] * (n - 1)
    
    # Format output
    t = 1
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    
    # Ensure output size constraints (not specified, but safe to check)
    assert len(data.encode()) <= 10 * 1024 * 1024, "Output too large"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```