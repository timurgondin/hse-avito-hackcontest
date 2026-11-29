```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: n=2, m=10, m1=15, m2=5, c1=100, c2=10
    # But we'll randomize only the free parameters while preserving the structure:
    # n=2, m < m1 but m >= m1+m2 is impossible, so we use m < m1 and m >= m2
    # to trigger the bug where first item is too heavy but both can be taken
    
    # Fix the critical structure: m1 > m, m2 <= m, m1+m2 <= m is impossible
    # So we need m >= m2 but m < m1, and we want both items to be takable together
    # Actually, for the described bug: m1 > m (so item 1 alone impossible), but m2 <= m
    # and the code incorrectly prints 100 when it shouldn't
    
    # Let's construct exactly the counterexample from the hypothesis:
    n = 2
    m = 10
    m1 = 15  # > m, so item 1 cannot be taken alone
    m2 = 5   # <= m, so item 2 can be taken
    c1 = 100
    c2 = 10
    
    # Verify: correct answer is 10 (only item 2), but buggy code prints 100
    # Build input
    data = f"{n} {m}\n"
    data += f"{m1} {m2}\n"
    data += f"{c1} {c2}\n"
    
    # Ensure data length is reasonable (no byte limit specified, but keep it compact)
    assert len(data.encode()) <= 1024, "Data too large"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```