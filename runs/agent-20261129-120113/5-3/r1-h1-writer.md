```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic worst-case: all elements equal to a positive constant
    # This triggers O(n^2) behavior in flawed solutions using monotonic stack
    # with incorrect handling of equal elements (non-strict inequality)
    n = 200000
    a_val = 1  # any positive constant works
    
    # Build the test case: one test with n elements all equal to a_val
    t = 1
    data = f"{t}\n{n}\n{' '.join([str(a_val)] * n)}\n"
    
    # Verify size constraints (well under typical limits)
    assert len(data.encode()) <= 1024 * 1024  # 1 MiB max
    print(data, end='')

if __name__ == '__main__':
    main()
```