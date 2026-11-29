```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 100000
    root = 1
    
    # Build right chain: i -> i+1 (right child), keys strictly increasing
    # All nodes black to satisfy TLE trigger condition
    data = []
    data.append(f"{n} {root}")
    
    for i in range(1, n + 1):
        left = "null" if i == n else "null"
        right = "null" if i == n else str(i + 1)
        key = i
        color = "B"
        data.append(f"{i} {key} {left} {right} {color}")
    
    result = "\n".join(data)
    assert len(result.encode()) <= 256 * 1024 * 1024
    print(result)

if __name__ == "__main__":
    main()
```