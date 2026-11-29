```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction for TLE: all elements equal to a positive constant
    # This triggers O(n^2) behavior in the buggy solution
    n = 200000
    a = [1] * n
    
    # Build input string
    data = []
    data.append("1\n")  # t = 1
    data.append(f"{n}\n")
    data.append(" ".join(map(str, a)) + "\n")
    
    result = "".join(data)
    # Ensure size constraint (256 MiB = 268435456 bytes, but we're well under)
    assert len(result.encode('utf-8')) <= 268435456
    print(result, end='')

if __name__ == "__main__":
    main()
```