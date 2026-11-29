```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction for TLE hypothesis: all elements equal and positive
    # n = 200000, a[i] = 1 for all i
    n = 200000
    a = [1] * n
    
    # Format output
    data = f"1\n{n}\n{' '.join(map(str, a))}\n"
    assert len(data.encode()) <= 400009
    print(data, end='')

if __name__ == "__main__":
    main()
```