```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic worst-case for TLE hypothesis: all equal elements > 0
    # n = 200000, a[i] = 1 for all i, t = 1
    n = 200000
    t = 1
    a = [1] * n
    
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```