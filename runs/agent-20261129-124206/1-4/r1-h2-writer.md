```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: n = 2, elements in reverse order [2, 1]
    n = 2
    arr = [2, 1]
    
    # Build test data
    data = f"{n}\n"
    data += " ".join(map(str, arr))
    
    # Verify constraints
    assert 0 <= n <= 10**6
    assert len(arr) == n
    for x in arr:
        assert -10**9 <= x <= 10**9
    
    # Output test
    print(data)

if __name__ == "__main__":
    main()
```