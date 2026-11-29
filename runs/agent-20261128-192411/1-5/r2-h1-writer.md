```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: K2=1, P2=1, N2=1 (F=1), K1>=2, M>=1
    # We'll construct a case where a>1 is valid but the flawed solution misses it
    
    # Choose a (number of flats per landing) > 1
    a = random.randint(2, 1000000)
    
    # Choose K1 such that K1 >= 2 and K1 <= a * M (valid apartment number)
    # To make it interesting, let M be large enough
    M = random.randint(1, 1000000)
    K1 = random.randint(2, min(a * M, 1000000))
    
    # K2=1, P2=1, N2=1 (fixed by hypothesis)
    K2 = 1
    P2 = 1
    N2 = 1
    
    # Verify that (K2=1) is in (P2=1, N2=1) with step a:
    # For apartment 1 in entrance 1, floor 1: 1 <= a*1 (true for any a>=1)
    # So this is always valid
    
    data = f"{K1} {M} {K2} {P2} {N2}"
    assert len(data.encode()) <= 100  # reasonable size check
    print(data)

if __name__ == "__main__":
    main()
```