```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construction: root (black) -> right child (red) -> right child (red)
    # All keys form a BST: root.key < right.key < right.right.key
    # This violates property 4: red node (right child) has red child (right grandchild)
    
    # Build minimal invalid tree: 3 nodes
    n = 3
    root_num = 1
    
    # Keys: 1, 2, 3 to satisfy BST property
    # Node 1: root, key=1, right=2, color=B
    # Node 2: key=2, right=3, color=R
    # Node 3: key=3, left=null, right=null, color=R
    
    # Format: first line "N root", then N lines of node descriptions
    data = f"{n} {root_num}\n"
    data += "1 1 null 2 B\n"
    data += "2 2 null 3 R\n"
    data += "3 3 null null R\n"
    
    # Ensure size constraint (no explicit limit given, but keep minimal)
    assert len(data.encode()) <= 1024, "Output too large"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```