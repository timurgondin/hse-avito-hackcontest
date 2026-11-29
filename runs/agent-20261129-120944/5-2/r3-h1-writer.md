```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: find array where max element is not at boundary
    # and some elements have bits outside max, causing incorrect computation
    # Example: [1, 3, 2] where mx=3, segment [0,1] gives (1&3)^(3&3)=1^3=2
    # But if code does mx & (xor of original elements) = 3 & (1^3)=3&2=2 (works here)
    # Need case where (a[i]&mx) XOR differs from mx & (a[i] XOR ...)
    
    # Key insight: (x&mx)^(y&mx) != mx&(x^y) in general
    # Example: x=2, y=1, mx=3: (2&3)^(1&3)=2^1=3, but mx&(x^y)=3&(2^1)=3&3=3 (still equal)
    # Try x=2, y=2, mx=3: (2&3)^(2&3)=2^2=0, mx&(2^2)=3&0=0 (equal)
    # Try x=1, y=2, mx=2: (1&2)^(2&2)=0^2=2, mx&(1^2)=2&3=2 (equal)
    # Try x=4, y=5, mx=5: (4&5)^(5&5)=4^5=1, mx&(4^5)=5&1=1 (equal)
    
    # Actually need case where some a[i] has bit not in mx, but (a[i]&mx) != a[i]
    # Let's use mx=3 (binary 11), and element 5 (binary 101)
    # Segment [5, 3]: (5&3)^(3&3)=1^3=2
    # mx & (5^3) = 3 & 6 = 2 (still equal!)
    
    # Try 3 elements: [5, 3, 1], segment [5,3,1] with mx=5
    # (5&5)^(3&5)^(1&5) = 5^1^1 = 5
    # mx & (5^3^1) = 5 & (5^3^1) = 5 & (5^2) = 5 & 7 = 5 (equal)
    
    # After analysis: the expression mx & (xor of a[i]) equals xor of (a[i]&mx) when mx is constant?
    # Let's prove: Let b[i] = a[i] & mx, c[i] = a[i] & ~mx, so a[i] = b[i] + c[i]
    # Then xor(a[i]) = xor(b[i] + c[i]) = xor(b[i]) xor xor(c[i]) (since b[i] and c[i] have disjoint bits)
    # mx & xor(a[i]) = mx & (xor(b[i]) xor xor(c[i])) = mx & xor(b[i]) (since mx & c[i] = 0)
    # But mx & xor(b[i]) = xor(b[i]) because b[i] are subsets of mx (all bits in b[i] are in mx)
    # So mx & xor(a[i]) = xor(b[i]) = xor(a[i] & mx)
    
    # So the hypothesis might be wrong? But problem says WA, so maybe implementation error elsewhere.
    # Let's construct a case where the max is not at boundary and the code misses it.
    
    # Use n=4, array [2, 3, 1, 2]
    # Segment [0,1]: mx=3, (2&3)^(3&3)=2^3=1
    # Segment [1,2]: mx=3, (3&3)^(1&3)=3^1=2
    # Segment [2,3]: mx=2, (1&2)^(2&2)=0^2=2
    # Segment [0,1,2]: mx=3, (2&3)^(3&3)^(1&3)=2^3^1=0
    # Segment [1,2,3]: mx=3, (3&3)^(1&3)^(2&3)=3^1^2=0
    # Max = 2
    
    # Try [1, 3, 2, 1] as in construction
    # Segment [0,1]: (1&3)^(3&3)=1^3=2
    # Segment [1,2]: (3&3)^(2&3)=3^2=1
    # Segment [2,3]: (2&3)^(1&3)=2^1=3  <- this is better!
    # So max=3
    
    # Let's build a test where the optimal segment has max not at boundary
    # and the code might miss it due to implementation error
    
    n = 4
    a = [1, 3, 2, 1]
    
    # Verify: segment [2,3] (0-indexed positions 2,3): a[2]=2, a[3]=1, mx=2
    # (2&2)^(1&2) = 2^0 = 2? Wait: 1&2=0, so 2^0=2
    # But 2&3=2, 1&3=1, so for segment [1,2] with mx=3: 3^1=2
    
    # Let me recalculate [1,3,2,1]:
    # [0,1]: mx=3, (1&3)^(3&3)=1^3=2
    # [1,2]: mx=3, (3&3)^(2&3)=3^2=1
    # [2,3]: mx=2, (2&2)^(1&2)=2^0=2
    # [0,1,2]: mx=3, 1^3^2=0
    # [1,2,3]: mx=3, 3^2^1=0
    # [0,1,2,3]: mx=3, 1^3^2^1=1
    # Max=2
    
    # Try [2, 3, 1]:
    # [0,1]: mx=3, 2^3=1
    # [1,2]: mx=3, 3^1=2
    # [0,1,2]: mx=3, 2