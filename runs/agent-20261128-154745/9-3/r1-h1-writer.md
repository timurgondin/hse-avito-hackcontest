```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 10**6
    # Generate n distinct large numbers, none of which is Fibonacci
    # Use deterministic construction: numbers of form 10^k + i for small i
    # such that they avoid Fibonacci numbers (which are sparse)
    # We'll generate numbers with ~5000 digits, all distinct, non-Fibonacci
    
    # Precompute Fibonacci numbers up to 5000 digits (about 23000 terms)
    fibs = set()
    a, b = 1, 1
    while True:
        if len(str(a)) > 5000:
            break
        fibs.add(a)
        a, b = b, a + b
    
    # Generate numbers: start from 10^4999 + offset, vary offset
    # Ensure numbers are not Fibonacci and are distinct
    data = [str(n)]
    offset = 0
    count = 0
    base = 10**4999  # smallest 5000-digit number
    
    # We need exactly n numbers, avoid Fibonacci numbers
    while count < n:
        candidate = base + offset
        if candidate not in fibs:
            data.append(str(candidate))
            count += 1
        offset += 1
        # Safety: avoid overflow (though 10^4999 + 10^6 is still ~5000 digits)
        if len(str(base + offset)) > 5000:
            base = 10**4999
            offset = 0
    
    print('\n'.join(data))

if __name__ == '__main__':
    main()
```