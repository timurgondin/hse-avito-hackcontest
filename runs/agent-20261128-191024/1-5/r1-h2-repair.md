```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction for K2 = 1, P2 = 1, N2 = 1, M = 10^6, K1 = 10^6
    # This creates a case where x > 10^6 is needed, but our generator only goes up to 10^6
    # However, per constraints all numbers <= 10^6, so we must respect that
    # We'll generate a valid input with K2=1, P2=1, N2=1, M=10^6, K1=10^6
    # This is valid per constraints and triggers the bug in the wrong solution
    
    K1 = 10**6
    M = 10**6
    K2 = 1
    P2 = 1
    N2 = 1
    
    data = f"{K1} {M} {K2} {P2} {N2}"
    assert len(data.encode()) <= 1000000  # generous limit
    print(data)

if __name__ == "__main__":
    main()
```