```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for hypothesis 2: BST violation in deeper node
    # Root = 5, left child = 3, right child = 7, left's right child = 6 (6 > 5 but in left subtree)
    n = 4
    root = 1
    
    # Build vertices with keys that violate BST globally but pass local checks
    # Vertex 1 (root): key=5, left=2, right=3, color=B
    # Vertex 2 (left child): key=3, left=null, right=4, color=B
    # Vertex 3 (right child): key=7, left=null, right=null, color=B
    # Vertex 4 (right child of 2): key=6, left=null, right=null, color=B
    
    # Ensure keys satisfy local BST (3 < 5, 6 > 3, 7 > 5) but violate global BST (6 > 5 in left subtree)
    vertices = [
        (1, 5, 2, 3, 'B'),
        (2, 3, 'null', 4, 'B'),
        (3, 7, 'null', 'null', 'B'),
        (4, 6, 'null', 'null', 'B')
    ]
    
    # Build output
    lines = [str(n), str(root)]
    for num, key, left, right, color in vertices:
        lines.append(f"{num} {key} {left} {right} {color}")
    
    data = "\n".join(lines) + "\n"
    assert len(data.encode()) <= 1024  # reasonable size check
    print(data, end='')

if __name__ == "__main__":
    main()
```