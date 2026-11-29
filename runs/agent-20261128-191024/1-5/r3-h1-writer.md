```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: K2=1, P2=1, N2=1, M=1, K1=10^6+1
    # This tests the case where F (apartments per floor) can be > 10^6
    # When M=1, F can be any value >= K2=1, and for K1=10^6+1, F might be > 10^6
    # A buggy solution that only checks F up to 10^6 would miss the correct solution
    
    M = 1
    K2 = 1
    P2 = 1
    N2 = 1
    # K1 = 10^6 + 1
    K1 = 1000001
    
    # Verify that with F = K1 (which is valid since K2=1 <= F), we get:
    # For apartment K2=1 in entrance P2=1, floor N2=1:
    #   (K2-1)//F = 0, so P2 = 0//M + 1 = 1, N2 = 0 % M + 1 = 1 ✓
    # For apartment K1=1000001 with F=1000001:
    #   (K1-1)//F = 1000000//1000001 = 0, so P1 = 0//1 + 1 = 1, N1 = 0 % 1 + 1 = 1
    
    # But if a solution only checks F up to 10^6, it won't consider F=1000001
    # and might incorrectly conclude no solution exists or find wrong values
    
    data = f"{K1} {M} {K2} {P2} {N2}"
    assert len(data.encode()) <= 100
    print(data)

if __name__ == "__main__":
    main()
```