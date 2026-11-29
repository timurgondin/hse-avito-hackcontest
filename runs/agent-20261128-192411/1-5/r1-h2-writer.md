```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: K2=1, P2=1, N2=1 (i.e., F=1)
    # We need a case where correct solution considers multiple apartment counts 'a',
    # but buggy solution only considers a=1.
    # Choose K1 such that multiple 'a' values yield valid (P1, N1).
    # For K2=1, P2=1, N2=1: total apartments per floor = a, per entrance = a*M.
    # Since K2=1 is in entrance 1, floor 1: 1 <= a (always true).
    # For K1, we want multiple valid 'a' values.
    
    # Let's pick M=10 (floors), and K1=5.
    # For a=1: entrance capacity = 10, so K1=5 is in entrance 1, floor 5.
    # For a=2: entrance capacity = 20, K1=5 is in entrance 1, floor 3 (since (5-1)//2 + 1 = 3).
    # For a=3: entrance capacity = 30, K1=5 is in entrance 1, floor 2 ((5-1)//3 + 1 = 2).
    # For a=4: entrance capacity = 40, K1=5 is in entrance 1, floor 2 ((5-1)//4 + 1 = 2).
    # For a=5: entrance capacity = 50, K1=5 is in entrance 1, floor 1 ((5-1)//5 + 1 = 1).
    # For a>=6: entrance capacity >=60, K1=5 is in entrance 1, floor 1.
    # So multiple solutions exist: (1,5), (1,3), (1,2), (1,2), (1,1), (1,1), ...
    # The problem says: if not uniquely determined, output 0 for ambiguous parts.
    # So correct answer should be P1=1, N1=0 (since floor varies).
    
    M = 10
    K1 = 5
    K2 = 1
    P2 = 1
    N2 = 1
    
    # Verify: K2=1, P2=1, N2=1 => a >= 1 (always true), and (K2 + a - 1) // a == N2 => 1//a == 1 => a=1.
    # Wait! This is the bug: for K2=1, the condition (K2 + a - 1) // a == N2 becomes (1 + a - 1) // a = a//a = 1, which equals N2=1 for ANY a>=1.
    # So the condition is always satisfied for a>=1.
    
    # Let's double-check: 
    # For a=1: (1+1-1)//1 = 1//1 = 1 == N2=1 ✓
    # For a=2: (1+2-1)//2 = 2//2 = 1 == N2=1 ✓
    # For a=3: (1+3-1)//3 = 3//3 = 1 == N2=1 ✓
    # So indeed, for K2=1, P2=1, N2=1, any a>=1 is possible.
    
    # Now for K1=5:
    # P1 = (K1-1) // (a*M) + 1
    # N1 = ((K1-1) % (a*M)) // a + 1
    
    # For a=1: P1 = (4)//10 + 1 = 0+1=1, N1 = (4%10)//1 + 1 = 4+1=5 → (1,5)
    # For a=2: P1 = (4)//20 + 1 = 0+1=1, N1 = (4%20)//2 + 1 = 4//2+1=2+1=3 → (1,3)
    # For a=3: P1 = (4)//30 + 1 = 0+1=1, N1 = (4%30)//3 + 1 = 4//3+1=1+1=2 → (1,2)
    # For a=4: P1 = (4)//40 + 1 = 0+1=1, N1 = (4%40)//4 + 1 = 4//4+1=1+1=2 → (1,2)
    # For a=5: P1 = (4)//50 + 1 = 0+1=1, N1 = (4%50)//5 + 1 = 4//5+1=0+1=1 → (1,1)
    # For a>=6: P1=1, N1=1 (since (4)//a = 0 for a>4)
    
    # So possible N1 values: 5,3,2,2,1,1,... → not unique → N1=0
    # P1 is always 1 → P1=1
    
    # Therefore correct output: "1 0"
    
    # But wait: the hypothesis says the buggy code only considers a=1, so it would output (1,5) → "1 5"
    # So this is a valid counterexample for WA.
    
    # Build test case
    data = f"{K1} {M} {K2} {P2} {N2}"
    assert len(data.encode()) <= 100  # well under any limit
    print(data)

if __name__ == "__main__":
    main()
```