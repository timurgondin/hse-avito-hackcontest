```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: tree with root (B, key=1) and one red child (key=2)
    # The red child has two NIL children (black by definition)
    # Path root -> child -> NIL has 2 black nodes (root and NIL)
    # But if code doesn't count NIL, it will count only 1 black node
    
    # We'll make a tree with 2 nodes to expose the bug
    n = 2
    root = 1
    
    # Root node: black, key=1, left=null, right=2
    # Right child: red, key=2, left=null, right=null
    
    # Generate random variations while preserving the bug-triggering structure
    key1 = 1
    key2 = key1 + random.randint(1, 100)
    
    # Ensure BST property: left < root < right (here root has only right child)
    # So key2 must be > key1 (already satisfied)
    
    # Build the test case
    lines = [str(n)]
    lines.append(str(root))
    
    # Node 1: root
    lines.append(f"1 {key1} null 2 B")
    
    # Node 2: right child
    lines.append(f"2 {key2} null null R")
    
    data = "\n".join(lines) + "\n"
    
    # Ensure size constraints (well under limits)
    assert len(data.encode()) <= 1024, "Test too large"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```