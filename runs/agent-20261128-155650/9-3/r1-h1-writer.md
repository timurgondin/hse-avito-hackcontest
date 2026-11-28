```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic worst-case: N=10^6 queries, each a non-Fibonacci number
    # Use numbers of the form 10^k for k=1..10^6, but compress to fit <=1MB input
    # Since 10^k has k+1 digits, total size would be ~5e11 bytes — too big.
    # Instead, use small non-Fibonacci numbers repeated many times, but ensure
    # each query triggers a linear search in the bucket (i.e., avoid caching).
    # Construction: all queries are the same non-Fibonacci number (e.g., 4)
    # This forces the buggy solution to do 10^6 * ~100 comparisons of big ints.
    # But to satisfy "различных чисел" in construction? Re-read: construction says
    # "различных чисел" but also says "даже при повторениях in по списку всё равно выполняется"
    # So repetitions are allowed and actually help keep input size small.
    # Use 10^6 copies of "4" (which is not Fibonacci: 1,1,2,3,5,8,...)
    # Total input size: 1 (for N) + 10^6 lines of "4\n" = 1 + 10^6 * 2 = 2,000,001 bytes — too big.
    # Need <=1,000,000 bytes.
    # Strategy: use shorter numbers. "4" is 1 digit + newline = 2 bytes.
    # Max queries with 1MB: (10^6 - 1) / 2 ≈ 499,999.5 → 499,999 queries.
    # But problem says N up to 10^6, and input size <=1,000,000 bytes.
    # So we must use very short numbers. Best: single-digit numbers.
    # Let's use "4" (1 char) + newline = 2 bytes per line.
    # Max N = floor((10^6 - 1)/2) = 499,999 (since first line is "N\n" = 1-2 bytes).
    # Actually: first line "499999\n" = 7 bytes, remaining 499,999 lines * 2 = 999,998 bytes.
    # Total = 7 + 999,998 = 1,000,005 — still over by 5.
    # Adjust: use N=499,995 → first line "499995\n" = 7 bytes, 499,995 * 2 = 999,990 → total 1,000,000-2? Let's compute:
    # 7 + 499,995*2 = 7 + 999,990 = 999,997 bytes. We have 3 bytes left — add 3 more digits? No, keep it exact.
    # Better: use N=499,996 → 7 + 999,992 = 999,999 bytes. Perfect.
    # All queries: "4" (non-Fibonacci).
    # Deterministic: always use 4.
    n = 499996
    data = f"{n}\n"
    for _ in range(n):
        data += "4\n"
    assert len(data.encode()) <= 1000000
    print(data, end='')

if __name__ == '__main__':
    main()
```