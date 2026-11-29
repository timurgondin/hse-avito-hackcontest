```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic worst-case for TLE hypothesis: all elements equal to 1
    # n = 200000, t = 1, a_i = 1 for all i
    n = 200000
    t = 1
    a = [1] * n
    
    # Build output data
    data = f"{t}\n"
    data += f"{n}\n"
    data += " ".join(map(str, a)) + "\n"
    
    # Verify size constraints (256 MiB = 268435456 bytes)
    assert len(data.encode()) <= 268435456, "Output too large"
    
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```