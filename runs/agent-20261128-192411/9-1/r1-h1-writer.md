```python
import sys
import math

def is_fibonacci(n):
    if n < 1:
        return False
    x = 5 * n * n
    return (math.isqrt(x + 4) ** 2 == x + 4) or (math.isqrt(x - 4) ** 2 == x - 4)

def generate_fibonacci_digits(digits):
    a, b = 1, 1
    while len(str(a)) < digits:
        a, b = b, a + b
    return a

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    state = seed
    def rand():
        nonlocal state
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        return state
    
    # Generate test case that triggers WA on float-based sqrt method
    # Use Fibonacci number with >= 15 digits (f_75 = 2111485077978050)
    fib = generate_fibonacci_digits(15)
    
    # Build test: N=1 followed by the problematic Fibonacci number
    n = 1
    data = f"{n}\n{fib}\n"
    
    # Ensure input size <= 1,000,000 bytes (trivially satisfied here)
    assert len(data.encode()) <= 1000000
    
    print(data, end='')

if __name__ == '__main__':
    main()
```