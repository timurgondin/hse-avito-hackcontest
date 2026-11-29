```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: root is black, has only right child (left is NIL), right child is black leaf
    # We'll build a tree where:
    # - root (node 1): black, key = 2, left = null, right = 2
    # - right child (node 2): black, key = 3, left = null, right = null
    # This should fail property 5: left path (root -> NIL) has 1 (NIL) + 1 (root black) = 2 black nodes
    #                                right path (root -> node2 -> NIL) has 2 (node2 black + NIL) + 1 (root black) = 3 black nodes
    
    n = 2
    root = 1
    
    # Generate keys ensuring BST property: root.key < right_child.key
    # root key = 2, right child key = 3
    keys = {1: 2, 2: 3}
    
    # Colors: root black, right child black
    colors = {1: 'B', 2: 'B'}
    
    # Structure: root has only right child (node 2), node 2 is leaf
    left = {1: 'null', 2: 'null'}
    right = {1: '2', 2: 'null'}
    
    # Build output
    lines = []
    lines.append(f"{n} {root}")
    
    # Add nodes in order 1, 2
    for i in [1, 2]:
        l = left[i]
        r = right[i]
        c = colors[i]
        k = keys[i]
        lines.append(f"{i} {k} {l} {r} {c}")
    
    data = "\n".join(lines) + "\n"
    assert len(data.encode()) <= 1024  # reasonable limit
    print(data, end='')

if __name__ == "__main__":
    main()
```