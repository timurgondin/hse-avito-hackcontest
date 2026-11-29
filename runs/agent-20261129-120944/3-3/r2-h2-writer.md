```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: tree with 3 nodes violating BST at depth >= 2
    # root (1): key=5, color=B, left=2
    # node 2: key=3, color=B, right=3
    # node 3: key=6, color=B, left=null, right=null
    # BST violation: node 3 (key=6) is in left subtree of root (key=5), but 6 > 5
    
    n = 3
    root = 1
    
    # Build vertex data
    vertices = [
        (1, 5, 2, "null", "B"),  # root
        (2, 3, "null", 3, "B"),  # left child of root
        (3, 6, "null", "null", "B")  # right child of node 2, violates BST
    ]
    
    # Format output
    lines = [str(n)]
    lines.append(str(root))
    for num, key, left, right, color in vertices:
        lines.append(f"{num} {key} {left} {right} {color}")
    
    data = "\n".join(lines) + "\n"
    assert len(data.encode()) <= 1024  # reasonable size check
    print(data, end="")

if __name__ == "__main__":
    main()
```