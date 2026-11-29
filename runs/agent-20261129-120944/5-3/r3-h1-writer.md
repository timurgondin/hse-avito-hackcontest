```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: build array where max interest is achieved on segment with multiple max positions
    # and initial ans (from length-2 segments) is <= some a[k], causing wrong skipping in WA solution
    
    # Strategy: create array where a[k] = M is local maximum, and segment [l, r] with max M gives high XOR
    # but M <= initial ans (max over all length-2 segments)
    
    # We'll construct: [M, x, M] where x is small, M has many bits set, and (M & M) ^ (x & M) ^ (M & M) = x & M
    # But for length-2 segments: 
    #   [M, x]: (M&M)^(x&M) = M ^ (x&M)
    #   [x, M]: (x&M)^(M&M) = same
    # So initial ans = M ^ (x&M)
    # We want M <= initial ans, i.e., M <= M ^ (x&M)
    # This happens when (x&M) has bits not in M? No, (x&M) ⊆ M, so M ^ (x&M) ≤ M.
    # So M <= M ^ (x&M) only if x&M = 0, then M ^ 0 = M, so M <= M holds.
    
    # Better: use [A, B, C] where max is C, and (A&C)^(B&C)^(C&C) = A&C ^ B&C ^ C
    # Let C = 3 (binary 11), A = 1, B = 2: 
    #   segment [1,3]: (1&3)^(2&3)^(3&3) = 1^2^3 = 0
    #   length-2: [1,2]: (1&2)^(2&2)=1^2=3; [2,3]:(2&2)^(3&2)=2^2=0 → ans=3
    #   but C=3 > ans=3? no, 3<=3, so if code skips when a[k]<=ans, it skips k=3.
    #   But max interest is 3 from [1,2], so no problem.
    
    # Need case where true max > max over length-2 segments, and max element <= initial ans.
    # Try: [2, 3, 1]
    # length-2: [2,3]: (2&3)^(3&3)=2^3=1; [3,1]:(3&3)^(1&3)=3^1=2 → ans=2
    # full segment [1,3]: max=3, (2&3)^(3&3)^(1&3)=2^3^1=0
    # not better.
    
    # Try: [1, 3, 2]
    # length-2: [1,3]:1^3=2; [3,2]:3^2=1 → ans=2
    # full: max=3, 1^3^2=0
    
    # Try: [0, 3, 3]
    # length-2: [0,3]:0^3=3; [3,3]:3^3=0 → ans=3
    # full: max=3, 0^3^3=0
    
    # Try: [2, 3, 3]
    # length-2: [2,3]:2^3=1; [3,3]:3^3=0 → ans=1
    # full: max=3, 2^3^3=2 > 1 → true max=2
    # and a[3]=3 > ans=1, so no skipping issue.
    
    # Try: [1, 2, 3]
    # length-2: [1,2]:1^2=3; [2,3]:2^3=1 → ans=3
    # full: max=3, 1^2^3=0
    
    # Try: [3, 2, 1]
    # length-2: [3,2]:3^2=1; [2,1]:2^1=3 → ans=3
    # full: max=3, 3^2^1=0
    
    # Try: [1, 1, 3]
    # length-2: [1,1]:0; [1,3]:1^3=2 → ans=2
    # full: max=3, 1^1^3=3 > 2 → true max=3
    # and a[3]=3 > ans=2, so no skipping.
    
    # Try: [2, 2, 3]
    # length-2: [2,2]:0; [2,3]:2^3=1 → ans=1
    # full: max=3, 2^2^3=3 > 1 → true max=3
    # a[3]=3 > ans=1
    
    # Try: [3, 1, 1]
    # length-2: [3,1]:3^1=2; [1,1]:0 → ans=2
    # full: max=3, 3^1^1=3 > 2 → true max=3
    # a[3]=1 <= ans=2 → if code skips k=3, but segment [1,3] has max=3 at position 1, not 3.
    # So need to skip the first occurrence of max? Let's make max at position 2.
    
    # Try: [1, 3, 1]
    # length-2: [1,3]:1^3=2; [3,1]:3^1=2 → ans=2
    # full: max=3, 1^3^1=3 > 2 → true max=3
    # a[2]=3 > ans=2, so no skipping.
    
    # Try: [2, 3, 1]
    # length-2: [2,3]:2^3=1; [3,1]:3^1=2 → ans=2
    # full: max=3, 2^3^1=0
    
    # Try: [1, 3, 2]
    # length-2: [1,3]:1^3=2; [3,2]:3^2=1 → ans=2
    # full: max=3, 1^3^2=0
    
    # Try: [0, 3, 