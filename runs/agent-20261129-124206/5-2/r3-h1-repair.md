```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction: strictly increasing array a[i] = i, n = 200000
    n = 200000
    a = list(range(n))
    
    # Format: t=1, then one test with n and array a
    data = "1\n" + str(n) + "\n" + " ".join(map(str, a)) + "\n"
    
    # Validate size: sum of n <= 200000, here exactly 200000
    assert len(data.encode()) <= 2 * 1024 * 1024  # well under 256 MiB
    print(data, end='')

if __name__ == "__main__":
    main()
```