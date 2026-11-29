```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 10**6
    # Construction: strictly increasing sequence to trigger worst-case behavior
    # of the buggy merge sort implementation described in the hypothesis
    data = [str(i + 1) for i in range(n)]
    result = f"{n}\n{' '.join(data)}"
    assert len(result.encode()) <= 256 * 1024 * 1024
    print(result)

if __name__ == "__main__":
    main()
```