```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 10**6
    # Generate worst-case for merge sort: strictly increasing sequence
    # This causes maximum comparisons and copies in merge sort
    data = ' '.join(str(i) for i in range(n))
    assert len(data.encode()) <= 256 * 1024 * 1024  # well under memory limit
    print(n)
    print(data)

if __name__ == '__main__':
    main()
```