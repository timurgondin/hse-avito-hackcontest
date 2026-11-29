```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA on BST check: tree where local BST holds but global BST violated
    # Root key=5, left child key=3, left child's right child key=6 (6 > 5 but in left subtree)
    # Minimal example: n=4, root=1
    # Vertices:
    # 1: key=5, left=2, right=3, color=B
    # 2: key=3, left=null, right=4, color=B
    # 3: key=7, left=null, right=null, color=B
    # 4: key=6, left=null, right=null, color=R
    
    # Randomize colors slightly (but keep root black, leaves black, red nodes have black parents)
    # Keep the structure but vary colors within constraints
    
    n = 4
    root = 1
    
    # Build vertex data with fixed structure but randomized colors (within constraints)
    # Vertex 1 (root): key=5, left=2, right=3
    # Vertex 2: key=3, left=null, right=4
    # Vertex 3: key=7, left=null, right=null
    # Vertex 4: key=6, left=null, right=null
    
    # Ensure: root black, red nodes have black parents, all leaves (null) black
    # Vertex 4 is red, so its parent (vertex 2) must be black
    # Vertex 2 is black (parent of red node 4)
    # Vertex 3 can be black or red, but if red, parent (root) must be black (which it is)
    
    # Randomize colors for vertices 3 and 4 (with constraints)
    color3 = 'B' if random.random() < 0.5 else 'R'
    color4 = 'R' if random.random() < 0.5 else 'B'
    
    # Ensure red node 4 has black parent (vertex 2 is always black)
    # If vertex 4 is red, vertex 2 must be black (it is)
    # If vertex 3 is red, root (vertex 1) must be black (it is)
    
    # Force vertex 2 to be black (since it's parent of potentially red node 4)
    # Force root to be black (required)
    vertices = [
        (1, 5, 2, 3, 'B'),
        (2, 3, 'null', 4, 'B'),
        (3, 7, 'null', 'null', color3),
        (4, 6, 'null', 'null', color4)
    ]
    
    # Build output
    data = f"{n}\n{root}\n"
    for num, key, left, right, color in vertices:
        data += f"{num} {key} {left} {right} {color}\n"
    
    # Ensure size constraints (no explicit limit given, but keep reasonable)
    assert len(data.encode()) <= 1024, "Test too large"
    
    print(data.strip())

if __name__ == "__main__":
    main()
```