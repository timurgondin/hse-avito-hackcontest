```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction from hypothesis: K2=1, P2=1, N2=1 (so F=1), M>=1, K1>=2
    # Choose M=10^6, K1=10^6, K2=1, P2=1, N2=1
    K1 = 10**6
    M = 10**6
    K2 = 1
    P2 = 1
    N2 = 1
    
    # Build input string
    data = f"{K1} {M} {K2} {P2} {N2}"
    assert len(data.encode()) <= 1000000  # Well under any reasonable limit
    print(data)

if __name__ == "__main__":
    main()
```