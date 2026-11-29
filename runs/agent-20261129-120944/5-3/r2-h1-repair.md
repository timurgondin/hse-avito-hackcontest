```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random generator
    def next_int():
        nonlocal seed
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        return seed
    
    t = 1
    n = 200000
    a = []
    for _ in range(n):
        a.append(next_int() % (1 << 18))
    
    # Construct worst-case for TLE: strictly increasing then decreasing
    # This maximizes number of candidates for maximums
    # But per problem constraints, sum of n <= 200000, so one test with n=200000 is allowed
    
    # Build data string
    data = f"{t}\n{n}\n"
    data += " ".join(map(str, a)) + "\n"
    
    assert len(data.encode()) <= 2 * 1024 * 1024  # 2 MiB limit
    print(data, end='')

if __name__ == "__main__":
    main()
```