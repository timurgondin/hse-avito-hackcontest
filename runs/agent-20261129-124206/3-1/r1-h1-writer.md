```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: tree with root having one red child (leaf) and one null child
    # Root is black, child is red -> violates property 3 (leaves must be black)
    # n=2, root=1, vertex 1: key=2, left=null, right=2, color=B
    # vertex 2: key=3, left=null, right=null, color=R
    
    n = 2
    root = 1
    
    # Generate keys ensuring BST property: root.key < right_child.key
    # root key = 2, right child key = 3 (so 2 < 3 holds)
    keys = [2, 3]
    
    # Colors: root black, right child red (violates leaf-black property)
    colors = ['B', 'R']
    
    # Build vertex descriptions
    # Vertex 1: left=null, right=2
    # Vertex 2: left=null, right=null
    lines = []
    lines.append(f"{n} {root}")
    
    # Vertex 1
    lines.append(f"1 {keys[0]} null 2 {colors[0]}")
    # Vertex 2
    lines.append(f"2 {keys[1]} null null {colors[1]}")
    
    data = "\n".join(lines) + "\n"
    
    # Ensure output fits in constraints (very small test)
    assert len(data.encode()) <= 1024
    
    print(data, end='')

if __name__ == "__main__":
    main()
```