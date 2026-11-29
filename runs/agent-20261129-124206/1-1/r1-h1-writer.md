```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 10**6
    # Deterministic worst-case: strictly increasing sequence to maximize
    # recursive splitting and merging without early termination
    # Using linear congruential generator for reproducibility
    a = list(range(n))
    
    # Build data string
    data = f"{n}\n" + " ".join(map(str, a)) + "\n"
    
    # Verify size constraint (256 MiB = 256 * 1024 * 1024 bytes)
    assert len(data.encode()) <= 256 * 1024 * 1024
    
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```