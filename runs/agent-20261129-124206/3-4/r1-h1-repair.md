```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 100000
    root = 1
    
    # Build a degenerate tree (chain) where each node has only right child
    # Keys increase along the chain to satisfy BST property
    # Colors alternate to avoid violating red-black property 4 (red node must have black parent)
    # Root is black, then red, black, red, ...
    
    data = []
    data.append(f"{n} {root}")
    
    for i in range(1, n + 1):
        key = i
        left = "null"
        right = str(i + 1) if i < n else "null"
        color = "B" if i % 2 == 1 else "R"
        data.append(f"{i} {key} {left} {right} {color}")
    
    result = "\n".join(data)
    assert len(result.encode()) <= 1024 * 1024  # 1 MB limit
    print(result)

if __name__ == "__main__":
    main()
```