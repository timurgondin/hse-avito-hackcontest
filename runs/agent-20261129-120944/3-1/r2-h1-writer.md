```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA on BST property: local checks pass but global BST violated
    # Example: root=5, left child=3, right child of 3 is 6 (6 > 5 but in left subtree)
    # We'll build a tree with n=4 nodes where BST property fails globally
    
    n = 4
    root_num = 1
    
    # Keys: root=5, left=3, right of left=6, right of root=7
    # Structure: 
    #   1 (key=5, left=2, right=4)
    #   2 (key=3, left=null, right=3)
    #   3 (key=6, left=null, right=null)
    #   4 (key=7, left=null, right=null)
    
    # Colors: all black to avoid red-red violation, root and leaves black by default
    # This satisfies properties 2,3,4 (no red nodes), but violates BST: 6 > 5 but 6 is in left subtree of 5
    
    vertices = [
        (1, 5, 2, 4, 'B'),
        (2, 3, 'null', 3, 'B'),
        (3, 6, 'null', 'null', 'B'),
        (4, 7, 'null', 'null', 'B')
    ]
    
    # Build output
    lines = [str(n), str(root_num)]
    for num, key, left, right, color in vertices:
        lines.append(f"{num} {key} {left} {right} {color}")
    
    data = "\n".join(lines) + "\n"
    assert len(data.encode()) <= 1024  # well under any reasonable limit
    print(data, end='')

if __name__ == "__main__":
    main()
```