```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for hypothesis 2: BST is correct but max(right) <= node.key check is wrong
    # Tree: root (key=3, B), right child (key=5, B), right child's left child (key=4, R)
    # All other children are NIL
    
    n = 3
    root = 1
    
    # Assign keys: root=3, right=5, right-left=4
    keys = {1: 3, 2: 5, 3: 4}
    
    # Colors: root=B, right=B, right-left=R
    colors = {1: 'B', 2: 'B', 3: 'R'}
    
    # Structure: root(1) has right=2, node 2 has left=3, all others are NIL
    left = {1: 'null', 2: 3, 3: 'null'}
    right = {1: 2, 2: 'null', 3: 'null'}
    
    # Build output
    lines = [str(n)]
    lines.append(str(root))
    
    for i in range(1, n+1):
        line = f"{i} {keys[i]} {left[i]} {right[i]} {colors[i]}"
        lines.append(line)
    
    data = "\n".join(lines) + "\n"
    
    # Verify size constraints (256 MiB = 268435456 bytes)
    assert len(data.encode()) <= 268435456, "Output too large"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```