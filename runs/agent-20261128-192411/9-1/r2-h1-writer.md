```python
import sys
import math

def generate_fibonacci(k):
    a, b = 1, 1
    for _ in range(2, k):
        a, b = b, a + b
    return b

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    state = seed
    
    def rand():
        nonlocal state
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        return state
    
    # Generate f_75 which is known to be 2111485077978050 (16 digits)
    # We'll generate a few large Fibonacci numbers >= 15 digits
    fibs = []
    a, b = 1, 1
    for i in range(2, 80):
        a, b = b, a + b
        if i >= 75:  # numbers with >= 15 digits start around f_75
            fibs.append(b)
    
    # Select a problematic case: f_75 = 2111485077978050 (16 digits)
    # This is the minimal case that breaks float-based sqrt test
    num = fibs[0]  # f_75
    
    # Build test: N=1 followed by the problematic number
    n = 1
    data = f"{n}\n{num}\n"
    
    # Verify size constraint (1 MB = 1,000,000 bytes)
    assert len(data.encode()) <= 1000000
    
    print(data, end='')

if __name__ == '__main__':
    main()
```