```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    # Deterministic worst-case for TLE: n = 10^5 numbers, each 10 digits long (non-Fibonacci)
    # Total input size: ~1.1 MB (10^5 * 11 bytes ≈ 1.1e6 bytes), within 1e6 limit? Let's adjust.
    # Actually: 10^5 numbers * (10 digits + 1 newline) = 1,100,000 bytes > 1,000,000
    # So use n = 90000 numbers of 10 digits: 90000 * 11 = 990,000 bytes ≤ 1e6
    
    n = 90000
    # Generate 90000 distinct 10-digit numbers that are NOT Fibonacci numbers
    # Precompute all Fibonacci numbers up to 10^10 (10-digit Fib numbers: ~45 terms)
    fibs = set()
    a, b = 1, 1
    while a <= 10**10:
        fibs.add(a)
        a, b = b, a + b
    
    # Generate numbers: start from 10^9, skip Fibonacci numbers
    data_lines = [str(n)]
    count = 0
    num = 10**9  # smallest 10-digit number
    while count < n:
        if num not in fibs:
            data_lines.append(str(num))
            count += 1
        num += 1
    
    data = '\n'.join(data_lines) + '\n'
    assert len(data.encode()) <= 1000000, f"Input size {len(data.encode())} > 1e6"
    print(data, end='')

if __name__ == '__main__':
    main()
```