```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random generator
    class RNG:
        def __init__(self, s):
            self.state = s
        def next(self):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return self.state
    rng = RNG(seed)
    
    # Build Fibonacci numbers up to 5000 digits
    fibs = set()
    a, b = 1, 1
    while len(str(a)) <= 5000:
        fibs.add(a)
        a, b = b, a + b
    
    # Target: n ≈ 19600 numbers, each ~50 digits, all non-Fibonacci
    # Max input size: 1,000,000 bytes
    # Each line: 50 digits + '\n' = 51 bytes → max n = floor(1e6 / 51) = 19607
    max_n = 19600
    # Generate numbers of form 10^49 + offset, but ensure they're not Fibonacci
    # Start from 10^49 (50-digit number), then increment by 1 each time
    base = 10**49
    numbers = []
    offset = 0
    while len(numbers) < max_n:
        num = base + offset
        if num not in fibs:
            numbers.append(num)
        offset += 1
    
    # Build input
    n = len(numbers)
    lines = [str(n)]
    for num in numbers:
        lines.append(str(num))
    data = '\n'.join(lines) + '\n'
    
    # Verify size constraint
    assert len(data.encode()) <= 1000000, f"Input size {len(data.encode())} exceeds 1MB limit"
    
    print(data, end='')

if __name__ == '__main__':
    main()
```