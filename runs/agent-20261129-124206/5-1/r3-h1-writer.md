```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: array with two local maxima where
    # the smaller one is in the middle and the larger one is near the end,
    # both less than global maximum.
    # Example: [0, 5, 0, 7, 0, 6, 0] where segment [5,6] = [6,0] should give 6
    # but may be missed due to incorrect pruning or wrong mx usage.
    
    # Build test case with t=1, n=7, a=[0,5,0,7,0,6,0]
    # This is the minimal construction that triggers the bug.
    t = 1
    n = 7
    a = [0, 5, 0, 7, 0, 6, 0]
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    
    # Ensure output size is reasonable (well under any realistic limit)
    assert len(data.encode()) <= 1024, "Output too large"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```