```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 100000
    root = 1
    
    # Generate chain: each node i has right child i+1 (for i < n), left = null
    # Keys increase along the chain to satisfy BST property
    # All nodes black to avoid early failure on red node rule
    
    data = []
    data.append(str(n))
    if n > 0:
        data.append(str(root))
    
    for i in range(1, n + 1):
        key = i
        left = 'null' if i == n else str(i + 1)  # Actually left is null, right is i+1
        right = 'null' if i == n else str(i + 1)
        color = 'B'
        data.append(f"{i} {key} {left} {right} {color}")
    
    result = "\n".join(data)
    assert len(result.encode()) <= 1024 * 1024  # 1 MB limit
    print(result)

if __name__ == "__main__":
    main()
```