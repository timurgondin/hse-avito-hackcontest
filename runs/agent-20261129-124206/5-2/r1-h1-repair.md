```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction: strictly increasing array a[i] = i, n = 200000
    n = 200000
    a = list(range(n))
    
    # Format output
    data = f"1\n{n}\n" + " ".join(map(str, a)) + "\n"
    assert len(data.encode()) <= 256 * 1024 * 1024
    print(data, end='')

if __name__ == "__main__":
    main()
```