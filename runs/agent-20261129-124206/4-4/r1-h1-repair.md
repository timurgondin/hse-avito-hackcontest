```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    class RNG:
        def __init__(self, s):
            self.state = s
        def next(self):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return self.state
    rng = RNG(seed)
    
    # Generate worst-case for TLE: one big block covering entire W x L
    W, L = 10000, 10000
    N = 1
    z1 = 0
    z2 = 10**9
    
    # Build input
    data = f"{N} {W} {L}\n"
    data += f"0 0 {z1} {W} {L} {z2}\n"
    
    # Validate size (should be under 3.7 MB as per telemetry)
    assert len(data.encode()) <= 3700000, "Input too large"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```