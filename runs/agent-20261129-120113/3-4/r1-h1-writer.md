```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 100000
    root = 1
    
    # Build a degenerate chain: each node i has right child i+1 (1 <= i < n)
    # All keys strictly increasing to satisfy BST property
    # All colors black to avoid early termination on red-red violation
    # This triggers the TLE scenario: O(n^2) operations due to repeated visited array clearing
    
    # Generate keys: start from 1, increment by 1 for each node
    keys = list(range(1, n + 1))
    
    # Build vertex descriptions
    lines = [str(n)]
    lines.append(str(root))
    
    for i in range(1, n + 1):
        left = str(i + 1) if i < n else "null"
        right = "null"
        color = "B"
        line = f"{i} {keys[i-1]} {left} {right} {color}"
        lines.append(line)
    
    data = "\n".join(lines) + "\n"
    
    # Ensure output size is reasonable (well under 256 MiB)
    assert len(data.encode()) <= 256 * 1024 * 1024
    
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```