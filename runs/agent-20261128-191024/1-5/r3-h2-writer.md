```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for hypothesis 2: K2 = 1, F > 1 (i.e., P2 >= 2 or N2 > 1)
    # We'll build a case where K2=1, but the floor F computed from (P2, N2) is > 1
    # This should lead to contradiction because apartment 1 must be on floor 1
    
    # Choose P2 and N2 such that F = (P2-1)*M + N2 > 1
    # Simplest: P2=1, N2=2, M=10 => F = 0*10 + 2 = 2 > 1
    # Then K2=1, and apartment 1 cannot be on floor 2 (must be on floor 1)
    # So this is a contradiction case
    
    M = random.randint(1, 10**6)
    P2 = 1
    N2 = 2
    K2 = 1
    
    # Now choose K1 such that there exists at least one valid configuration
    # But due to the bug in hypothesis, the solution might fail to find it
    # For contradiction, we need that no valid 'a' (quart per floor) exists
    # With K2=1, F>1, the condition (K2 + a - 1) // a == F becomes 1//a == F
    # Which is only true if a=1 and F=1, but F>1, so no solution exists
    
    # So this is a valid contradiction case: should output "-1 -1"
    # But we need to ensure it's not trivially caught by other checks
    
    # Let's make K1 arbitrary, say 100
    K1 = random.randint(1, 10**6)
    
    data = f"{K1} {M} {K2} {P2} {N2}"
    assert len(data.encode()) <= 100  # safe bound
    print(data)

if __name__ == "__main__":
    main()
```