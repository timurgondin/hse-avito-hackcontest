```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: a1 = 2^18 - 1, a2 = ... = an = 0, n >= 7502
    # To ensure the optimal segment is longer than 7500, we need n > 7501
    # Let's choose n = 7502 + random(0, 100) to make it slightly larger
    n = 7502 + random.randint(0, 100)
    
    # Build array: first element is 2^18 - 1, rest are zeros
    a = [(1 << 18) - 1] + [0] * (n - 1)
    
    # Format output: t=1 test case
    data = f"1\n{n}\n{' '.join(map(str, a))}\n"
    
    # Ensure output size is reasonable (well under any byte limit)
    assert len(data.encode()) <= 100000, "Output too large"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```