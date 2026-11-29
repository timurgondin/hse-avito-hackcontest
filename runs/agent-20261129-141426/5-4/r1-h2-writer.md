```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction: worst-case for hypothesis 2 — all zeros, n=200000
    n = 200000
    a = [0] * n
    t = 1
    data = f"{t}\n{n}\n{' '.join(map(str, a))}\n"
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```