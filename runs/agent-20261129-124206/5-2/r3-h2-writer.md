```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: create array where a segment [l, r] has max m < global_max,
    # and the segment lies in a "descending tail" after global_max, so recursive processing misses it.
    # Example: [5, 3, 4, 2] where segment [1,2] (0-indexed [1,2]) = [3,4] has max=4, but global_max=5.
    # In recursive processing, after splitting at index 0 (value 5), right part [1,3] has max at index 2 (value 4).
    # However, the algorithm may not correctly compute XOR with (a_i & 4) for subsegments within [1,2].
    
    # Build test case with t=1, n=4, a=[5,3,4,2]
    # This should expose the bug where (a_i & m) is computed using mx=5 instead of m=4 for subsegments.
    
    t = 1
    n = 4
    a = [5, 3, 4, 2]
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    assert len(data.encode()) <= 1024
    print(data, end='')

if __name__ == '__main__':
    main()
```