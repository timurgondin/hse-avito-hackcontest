```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random generator
    class RNG:
        def __init__(self, s):
            self.state = s & ((1 << 32) - 1)
        def next(self):
            self.state = (self.state * 1103515245 + 12345) & ((1 << 32) - 1)
            return self.state
        def rand(self, lo, hi):
            return lo + (self.next() % (hi - lo + 1))
    
    rng = RNG(seed)
    
    t = 1
    n = 200000
    a = [0] * n
    # Construct strictly decreasing array with unique values in [0, 2^18)
    # Start from high value and decrease by 1 each time
    start_val = (1 << 18) - 1 - n
    for i in range(n):
        a[i] = start_val + i
    
    # Build output
    out = []
    out.append(str(t))
    out.append(str(n))
    out.append(' '.join(map(str, a)))
    
    data = '\n'.join(out)
    assert len(data.encode()) <= 256 * 1024 * 1024
    print(data)

if __name__ == '__main__':
    main()
```