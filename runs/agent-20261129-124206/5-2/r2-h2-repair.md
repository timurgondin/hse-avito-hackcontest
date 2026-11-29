```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = 200000
    a = [0] * n
    # Construct array to trigger the bug: long segment with local maximum m < global max
    # Example: [3, 2, 1, 2] repeated to create many such segments
    # But need sum of n <= 200000, so one test case with n=200000
    # Build pattern: [3, 2, 1, 2] repeated
    pattern = [3, 2, 1, 2]
    for i in range(n):
        a[i] = pattern[i % 4]
    
    # Ensure it's valid
    assert len(a) == n
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    assert len(data.encode()) <= 256 * 1024 * 1024
    print(data, end='')

if __name__ == '__main__':
    main()
```