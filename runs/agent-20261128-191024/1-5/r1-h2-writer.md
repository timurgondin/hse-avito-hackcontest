```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for Hypothesis 2: K2 = 1, P2 = 1, N2 = 1 (so g_N2 = 1, F = 1)
    # We need cases where x > 10^6 is required to get different p1/n1 values
    # For K2=1, P2=1, N2=1: x can be any positive integer, and g_N2 = 1 always holds
    
    # Choose x (quar per floor) to be large: > 10^6
    x = 10**6 + random.randint(1, 10**6)
    
    # M: number of floors (>= 1)
    M = random.randint(1, 10**6)
    
    # K2 = 1, P2 = 1, N2 = 1 (fixed by construction)
    K2 = 1
    P2 = 1
    N2 = 1
    
    # K1: choose such that it requires x > 10^6 to determine unique p1, n1
    # For uniqueness: if x is large enough, then p1 = 1, n1 = 1 for K1 <= x
    # But if we pick K1 > x, then p1 and n1 depend on x, and if x > 10^6,
    # a solution that only checks x up to 10^6 won't find the correct one
    
    # Let's pick K1 = x + 1, so:
    # p1 = ((K1-1)//x)//M + 1 = (x//x)//M + 1 = 1//M + 1
    # If M >= 2, then 1//M = 0, so p1 = 1
    # n1 = ((K1-1)//x) % M + 1 = (1) % M + 1 = 2 (if M >= 2)
    # But if M = 1, then n1 = 1 % 1 + 1 = 0 + 1 = 1
    
    # To make it ambiguous for solutions that only check x up to 10^6:
    # We want multiple x values to produce different (p1, n1) pairs
    # For K1 = x + 1, p1 = 1, n1 = 2 when M >= 2
    # For K1 = 2*x + 1, p1 = 2, n1 = 2 when M >= 2
    
    # Let's pick M = 10^6 to maximize ambiguity
    M = 10**6
    
    # K1 = x + 1 ensures p1 = 1, n1 = 2 (since (x)//x = 1, 1 % 10^6 = 1, n1 = 2)
    K1 = x + 1
    
    data = f"{K1} {M} {K2} {P2} {N2}"
    assert len(data.encode()) <= 1000
    print(data)

if __name__ == "__main__":
    main()
```