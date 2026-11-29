```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: array where max interest is achieved on segment
    # where maximum appears at multiple positions, and solution incorrectly skips such segments
    # due to condition a[k] <= ans and wrong initialization
    
    # We'll build an array where:
    # - Global maximum is small enough to be skipped early
    # - Some local maximum (not global) gives higher interest
    # - Multiple positions have the same maximum value in a segment
    
    # Key idea: make ans initialized to some value, then have a local maximum equal to ans
    # so that condition "if a[k] <= ans: continue" skips it, but this segment actually gives higher interest
    
    # Example: [2, 1, 2]
    # Segments:
    # [2,1]: (2&2)^(1&2) = 2^0 = 2
    # [1,2]: (1&2)^(2&2) = 0^2 = 2
    # [2,1,2]: (2&2)^(1&2)^(2&2) = 2^0^2 = 0
    # But if we have [3, 2, 1, 2]:
    # Consider segment [2,1,2] (positions 2..4): max=2, interest = (2&2)^(1&2)^(2&2) = 2^0^2 = 0
    # Consider segment [2,1] (positions 2..3): (2&2)^(1&2) = 2^0 = 2
    # Consider segment [1,2] (positions 3..4): (1&2)^(2&2) = 0^2 = 2
    # Consider segment [3,2] (positions 1..2): (3&3)^(2&3) = 3^2 = 1
    # Consider segment [2,1,2,3] - no, max changes
    
    # Better: [1, 2, 1, 2]
    # Segment [2,1,2] (positions 2..4): max=2, interest = (2&2)^(1&2)^(2&2) = 2^0^2 = 0
    # Segment [1,2] (positions 1..2): (1&2)^(2&2) = 0^2 = 2
    # Segment [2,1] (positions 2..3): (2&2)^(1&2) = 2^0 = 2
    # Segment [1,2,1] (positions 1..3): max=2, interest = (1&2)^(2&2)^(1&2) = 0^2^0 = 2
    # Segment [2,1,2] (positions 2..4): max=2, interest = 2^0^2 = 0
    # Segment [1,2,1,2] (positions 1..4): max=2, interest = 0^2^0^2 = 0
    
    # Let's try [2, 3, 2, 1]
    # Global max = 3 at position 2
    # Segment [2,3]: (2&3)^(3&3) = 2^3 = 1
    # Segment [3,2]: (3&3)^(2&3) = 3^2 = 1
    # Segment [2,3,2]: (2&3)^(3&3)^(2&3) = 2^3^2 = 3
    # Segment [3,2,1]: (3&3)^(2&3)^(1&3) = 3^2^1 = 0
    # Segment [2,3,2,1]: max=3, interest = 2^3^2^1 = 2
    # So max interest = 3 from [2,3,2]
    
    # Now make a case where local max (2) gives higher interest than global max (3)
    # Try [1, 2, 3, 2, 1]
    # Segment [2,3,2]: max=3, interest = (2&3)^(3&3)^(2&3) = 2^3^2 = 3
    # Segment [1,2]: (1&2)^(2&2) = 0^2 = 2
    # Segment [2,3]: (2&3)^(3&3) = 2^3 = 1
    # Segment [3,2]: (3&3)^(2&3) = 3^2 = 1
    # Segment [2,1]: (2&1)^(1&1) = 0^1 = 1
    # Segment [2,3,2,1]: max=3, interest = 2^3^2^1 = 2
    # Segment [1,2,3]: max=3, interest = 0^2^3 = 1
    
    # Try [2, 1, 2, 3]
    # Segment [2,1,2]: max=2, interest = (2&2)^(1&2)^(2&2) = 2^0^2 = 0
    # Segment [1,2]: (1&2)^(2&2) = 0^2 = 2
    # Segment [2,1]: (2&1)^(1&1) = 0^1 = 1
    # Segment [2,3]: (2&3)^(3&3) = 2^3 = 1
    # Segment [1,2,3]: max=3, interest = 0^2^3 = 1
    # Segment [2,1,2,3]: max=3, interest = 2^0^2^3 = 3
    
    # Try [3, 2, 1, 2, 3]
    # Global max = 3 at positions 1 and 5
    # Segment [2,1,2]: max=2, interest = 2^0^2 = 0
    # Segment [1,2]: (1&2)^(2&2) = 0^2 = 2
    # Segment [2,1]: (2&1)^(1&1) = 0^1 = 1
    # Segment [1,2,3]: max=3, interest = 0^2^3 = 1
   