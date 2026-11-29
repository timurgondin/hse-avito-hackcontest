```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: red node with one black child and one NIL child
    # n=2: root (red) has one black child, other child is NIL
    n = 2
    root = 1
    
    # Generate keys ensuring BST property: root.key > left_child.key
    # root: key = 2, left = 2, right = null, color = R
    # node 2: key = 1, left = null, right = null, color = B
    
    # Randomize slightly but keep the critical structure
    base_key = random.randint(10, 100)
    root_key = base_key + 1
    child_key = base_key - 1
    
    # Build vertex data
    vertices = [
        f"1 {root_key} 2 null R",
        f"2 {child_key} null null B"
    ]
    
    # Format output
    data = f"{n}\n{root}\n" + "\n".join(vertices)
    
    # Ensure size constraints (no explicit limit given, but keep reasonable)
    assert len(data.encode()) <= 1024, "Output too large"
    
    print(data)

if __name__ == "__main__":
    main()
```