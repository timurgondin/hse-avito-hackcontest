```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic worst-case for TLE hypothesis: F = (P2-1)*M + N2 > 1
    # Choose M = 10^6, P2 = 2, N2 = 1 => F = (2-1)*10^6 + 1 = 1000001 (prime)
    # Then F-1 = 1000000 has many small divisors, but the loop runs 10^6 times regardless
    # Set K2 = 1000000 (so it's in the same building), K1 = 1000000
    # This forces the solution to iterate over all a in [1, 10^6] in the TLE solution
    
    M = 10**6
    P2 = 2
    N2 = 1
    K2 = 10**6
    K1 = 10**6
    
    # Verify constraints: all numbers <= 10^6, positive integers
    assert all(x <= 10**6 and x > 0 for x in [K1, M, K2, P2, N2])
    
    # Build test case string
    data = f"{K1} {M} {K2} {P2} {N2}"
    
    # Output the test
    print(data)

if __name__ == "__main__":
    main()
```