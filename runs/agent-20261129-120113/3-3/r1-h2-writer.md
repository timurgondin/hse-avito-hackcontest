```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: 3-node tree violating BST globally
    # Root: key=5, black
    # Left child: key=3, black
    # Right child of left: key=6, black (violates BST: 6 > 5 but in left subtree of 5)
    
    n = 3
    root = 1
    
    # Build vertex list with controlled keys and structure
    # Vertex 1: root, key=5, left=2, right=null
    # Vertex 2: left child, key=3, left=null, right=3
    # Vertex 3: right child of 2, key=6, left=null, right=null
    
    # Randomize colors slightly (but keep required constraints)
    # Root must be black, all leaves (nulls) are implicitly black
    # To trigger WA, make all explicit nodes black (so red-black rules 3-4 hold)
    # but BST fails because 6 > 5 in left subtree of 5
    
    colors = ['B', 'B', 'B']  # All black to avoid violating red-black rules 3-4
    
    # Build output
    data = f"{n}\n{root}\n"
    data += f"1 5 2 null {colors[0]}\n"
    data += f"2 3 null 3 {colors[1]}\n"
    data += f"3 6 null null {colors[2]}\n"
    
    # Verify size constraint (no explicit limit given, but keep reasonable)
    assert len(data.encode()) <= 1024, "Test too large"
    
    print(data, end='')

if __name__ == '__main__':
    main()
```