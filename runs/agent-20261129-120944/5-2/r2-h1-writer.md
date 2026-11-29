```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: find array where max element is not at edge
    # and interest = (a[l]&mx)^(a[l+1]&mx)^...^(a[r]&mx) is missed by wrong formula
    
    # We'll construct small counterexample: [1, 3, 2]
    # For segment [0,1] (0-indexed): mx=3, interest = (1&3)^(3&3)=1^3=2
    # But if code does mx & (xor_all) = 3 & (1^3)=3&2=2 (correct here)
    # Try [2, 3, 1]: mx=3, segment [0,1]: (2&3)^(3&3)=2^3=1
    # mx & (2^3)=3&1=1 (still correct)
    
    # Need case where a[i] & mx != a[i] for some i, and XOR of masked != mx & (XOR of original)
    # Example: a=[5,7,2], mx=7 (111), 5=101, 2=010
    # (5&7)^(7&7)^(2&7) = 5^7^2 = 0
    # mx & (5^7^2) = 7 & (5^7^2) = 7 & (5^5) = 7&0=0 (still same)
    
    # Try: a=[3,5,1], mx=5 (101), segment [0,1]: (3&5)^(5&5)=1^5=4
    # mx & (3^5) = 5 & (3^5)=5&6=4 (still same)
    
    # Key insight: (a&mx)^(b&mx) != (a^b)&mx in general!
    # Example: a=1 (01), b=2 (10), mx=3 (11)
    # (1&3)^(2&3)=1^2=3, (1^2)&3=3&3=3 (same)
    # Try a=1, b=3, mx=2: (1&2)^(3&2)=0^2=2, (1^3)&2=2&2=2 (same)
    
    # Actually: (x&z)^(y&z) = (x^y)&z always holds!
    # So the hypothesis construction must be different: maybe code uses wrong mx?
    
    # Re-read hypothesis: "отрезок, в котором есть элементы, у которых a[i] & mx ≠ a[i]"
    # But since mx is max of segment, for any a[i] in segment: a[i] <= mx, so a[i] & mx = a[i]
    # So this condition never happens! Hypothesis flawed.
    
    # But wait: maybe mx is computed incorrectly? Or maybe they use global max instead of segment max?
    # Hypothesis says: "в solve вычисляется mx & (xoor) или mx & (xoor ^ mx)"
    # If mx is not the segment max but some other value, then a[i] & mx != a[i] possible.
    
    # Let's construct test where algorithm uses wrong mx (e.g., first element instead of max)
    # Example: [1, 3, 2], algorithm assumes mx=1 (first element), segment [0,1]
    # Correct mx=3, interest=(1&3)^(3&3)=1^3=2
    # Wrong mx=1, computes 1 & (1^3)=1&2=0 or 1 & (2^1)=1&3=1, misses 2
    
    # So we need: segment where actual max is larger than some reference value used in code
    
    # Build test: n=3, a=[1, 3, 2]
    # t=1, n=3, array=[1,3,2]
    
    t = 1
    n = 3
    a = [1, 3, 2]
    
    data = f"{t}\n"
    data += f"{n}\n"
    data += " ".join(map(str, a)) + "\n"
    
    assert len(data.encode()) <= 1024
    print(data, end='')

if __name__ == "__main__":
    main()
```