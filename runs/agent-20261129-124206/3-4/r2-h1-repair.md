```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 100000
    root = 1
    
    # Build a right chain: i has right child i+1, left = null
    # Keys: increasing sequence to satisfy BST property
    # All nodes black to avoid red-red violations, but root black already
    # This triggers O(n^2) behavior in buggy solution that reinitializes visited for each inorder call
    
    lines = []
    lines.append(f"{n} {root}")
    
    for i in range(1, n + 1):
        key = i
        left = "null" if i == n else "null"  # no left children
        right = "null" if i == n else str(i + 1)
        color = "B"
        lines.append(f"{i} {key} {left} {right} {color}")
    
    data = "\n".join(lines)
    assert len(data.encode()) <= 1024 * 1024  # 1 MB limit
    print(data)

if __name__ == "__main__":
    main()
```