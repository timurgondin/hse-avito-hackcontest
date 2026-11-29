```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 100000
    # Build a right chain BST: node i has key = i, right child = i+1 (if exists), left = null
    # All nodes black to satisfy BST property and avoid red-red violations
    # Root is 1
    data = f"{n} 1\n"
    for i in range(1, n + 1):
        left = "null" if i == n else "null"  # left child always null
        right = "null" if i == n else str(i + 1)
        key = i
        color = "B"
        data += f"{i} {key} {left} {right} {color}\n"
    
    # Ensure output size is reasonable (well under 256 MiB)
    assert len(data.encode()) <= 256 * 1024 * 1024
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```