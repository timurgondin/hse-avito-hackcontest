```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic worst-case for TLE hypothesis: n=200000, all zeros
    n = 200000
    t = 1
    data = f"{t}\n{n}\n" + " ".join(["0"] * n) + "\n"
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```