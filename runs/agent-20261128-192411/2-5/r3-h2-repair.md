```python
import sys

def main():
    seed = int(sys.argv[1])
    # Generate Fibonacci numbers up to 10^9
    fib = [1, 1]
    while True:
        next_fib = fib[-1] + fib[-2]
        if next_fib > 10**9:
            break
        fib.append(next_fib)
    
    # Use the largest pair of consecutive Fibonacci numbers <= 10^9
    k = len(fib) - 1
    a = fib[k]
    b = fib[k-1]
    
    # Ensure a > b (swap if needed)
    if a < b:
        a, b = b, a
    
    data = f"{a}\n{b}\n"
    assert len(data.encode()) <= 100  # generous limit for input size
    print(data, end='')

if __name__ == "__main__":
    main()
```