```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 10**6
    # Generate pseudo-random numbers using LCG
    a = 1103515245
    c = 12345
    m = 2**31
    x = seed
    arr = []
    for _ in range(n):
        x = (a * x + c) % m
        arr.append(x - 2**30)  # Shift to [-10^9, 10^9]
    
    # Build output string
    data = str(n) + "\n" + " ".join(map(str, arr)) + "\n"
    # Ensure size constraint (256 MiB = 268435456 bytes, but we'll be much smaller)
    assert len(data.encode()) <= 268435456
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```