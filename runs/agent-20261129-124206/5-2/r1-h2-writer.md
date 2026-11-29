```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for hypothesis 2: find array where max interest is achieved on segment
    # not containing global maximum but containing local maximum, and current approach misses it.
    # Based on analysis: need segment where max < global_max, and XOR computation with global_max
    # doesn't capture the correct value.
    
    # Key idea: use array where global max is at edge, and inner segment has its own max.
    # Example: [10, 7, 5, 7, 10] - but need specific bit patterns.
    # Better: [4, 3, 2, 3, 4] with bits: 100, 011, 010, 011, 100
    # Segment [1,3] (0-indexed [1,3]): elements [3,2,3], max=3, interest = (3&3)^(2&3)^(3&3)=3^2^3=2
    # Segment [1,2]: [3,2], max=3, interest=3^2=1
    # Segment [2,3]: [2,3], max=3, interest=2^3=1
    # But need case where inner segment's max is less than global max.
    
    # Try: [5, 3, 2, 3, 5] (101, 011, 010, 011, 101)
    # Global max=5 at positions 0,4. Segment [1,3]: [3,2,3], max=3, interest=3^2^3=2
    # Segment [1,2]: [3,2], max=3, interest=3^2=1
    # Segment [2,3]: [2,3], max=3, interest=2^3=1
    # Segment [0,1]: [5,3], max=5, interest=5&5 ^ 3&5 = 5^1=4
    # Segment [3,4]: [3,5], max=5, interest=3^5=6
    # Segment [0,4]: max=5, interest=5^3^2^3^5=2
    # Max=6 from [3,4]
    
    # Need case where inner segment has higher interest than any segment containing global max.
    # Try: [1, 3, 2, 3, 1] (001, 011, 010, 011, 001)
    # Global max=3 at positions 1,3.
    # Segment [2,3]: [2,3], max=3, interest=2^3=1
    # Segment [1,2]: [3,2], max=3, interest=3^2=1
    # Segment [1,3]: [3,2,3], max=3, interest=3^2^3=2
    # Segment [0,1]: [1,3], max=3, interest=1^3=2
    # Segment [3,4]: [3,1], max=3, interest=3^1=2
    # Segment [0,4]: [1,3,2,3,1], max=3, interest=1^3^2^3^1=2
    # All give 2.
    
    # Try: [2, 1, 2, 1, 2] (010, 001, 010, 001, 010)
    # Global max=2 at positions 0,2,4.
    # Segment [1,2]: [1,2], max=2, interest=1^2=3
    # Segment [2,3]: [2,1], max=2, interest=2^1=3
    # Segment [3,4]: [1,2], max=2, interest=1^2=3
    # Segment [0,1]: [2,1], max=2, interest=2^1=3
    # Segment [1,3]: [1,2,1], max=2, interest=1^2^1=2
    # Segment [0,2]: [2,1,2], max=2, interest=2^1^2=1
    # Max=3.
    
    # Need case where inner segment has max < global max.
    # Try: [4, 2, 1, 2, 4] (100, 010, 001, 010, 100)
    # Global max=4 at positions 0,4.
    # Segment [1,3]: [2,1,2], max=2, interest=(2&2)^(1&2)^(2&2)=2^0^2=0
    # Segment [1,2]: [2,1], max=2, interest=2^0=2
    # Segment [2,3]: [1,2], max=2, interest=0^2=2
    # Segment [0,1]: [4,2], max=4, interest=4&4 ^ 2&4 = 4^0=4
    # Segment [3,4]: [2,4], max=4, interest=0^4=4
    # Segment [0,4]: max=4, interest=4^0^0^0^4=0
    # Max=4.
    
    # Try: [3, 1, 2, 1, 3] (011, 001, 010, 001, 011)
    # Global max=3 at positions 0,4.
    # Segment [1,3]: [1,2,1], max=2, interest=1^2^1=2
    # Segment [1,2]: [1,2], max=2, interest=1^2=3
    # Segment [2,3]: [2,1], max=2, interest=2^1=3
    # Segment [0,1]: [3,1], max=3, interest=3^1=2
    # Segment [3,4]: [1,3], max=3, interest=1^3=2
    # Segment [0,4]: max=3, interest=3^1^2^1^3=2
    # Max=3 from [1,2] or [2,3].
