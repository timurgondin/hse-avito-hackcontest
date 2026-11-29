```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: long array with a huge value far from the beginning
    # a[0] = 0, a[1..(n-2)] = 0, a[n-1] = (1 << 18) - 1 (max allowed value < 2^18)
    # This creates a test case where the optimal segment [0, n-1] has interest = max_val
    # but any solution checking only segments of length <= 7500 will miss it if n > 7501
    
    # Choose n just above 7500 to ensure the optimal segment is longer than 7500
    n = 7501 + random.randint(1, 1000)  # n in [7502, 8501]
    
    # Build array: first element 0, middle elements 0, last element max possible
    a = [0] * n
    a[-1] = (1 << 18) - 1  # 262143, the maximum allowed value
    
    # Format output: t=1 test case, then n and array
    t = 1
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    
    # Verify constraints
    assert len(data.encode()) <= 256 * 1024  # well under 256 MiB memory limit
    
    print(data, end='')

if __name__ == "__main__":
    main()
```