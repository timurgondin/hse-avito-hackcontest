```python
import sys
import math

def is_fibonacci(n):
    if n < 1:
        return False
    # Check using integer arithmetic: n is Fibonacci iff 5*n^2 + 4 or 5*n^2 - 4 is a perfect square
    x = 5 * n * n
    for s in (x + 4, x - 4):
        if s >= 0:
            root = int(math.isqrt(s))
            if root * root == s:
                return True
    return False

def generate_fibonacci_numbers(max_digits=5000):
    fibs = []
    a, b = 1, 1
    while len(str(a)) <= max_digits:
        fibs.append(a)
        a, b = b, a + b
    return fibs

def main():
    seed = int(sys.argv[1])
    # Generate all Fibonacci numbers up to 5000 digits
    fibs = generate_fibonacci_numbers(5000)
    
    # Use seed to select a Fibonacci number with >= 15 digits
    # Find first Fibonacci number with at least 15 digits
    idx_15 = 0
    for i, f in enumerate(fibs):
        if len(str(f)) >= 15:
            idx_15 = i
            break
    
    # Select a Fibonacci number with many digits (to trigger precision issues in float-based solution)
    # Use seed to pick an index >= idx_15
    idx = (seed % (len(fibs) - idx_15)) + idx_15
    num = fibs[idx]
    
    # Build test: N=1, then the number
    data = "1\n" + str(num) + "\n"
    assert len(data.encode()) <= 1000000
    print(data, end='')

if __name__ == "__main__":
    main()
```