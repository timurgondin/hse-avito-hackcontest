```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction: t=1, n=200000, all a_i=1
    # This matches the TLE hypothesis: 7500 * 200000 = 1.5e9 operations
    t = 1
    n = 200000
    a = [1] * n
    
    # Build output data
    data = f"{t}\n"
    data += f"{n}\n"
    data += " ".join(map(str, a)) + "\n"
    
    # Ensure size constraint (no explicit limit given, but keep reasonable)
    assert len(data.encode()) <= 10 * 1024 * 1024  # 10 MB safety margin
    
    print(data, end='')

if __name__ == "__main__":
    main()
```