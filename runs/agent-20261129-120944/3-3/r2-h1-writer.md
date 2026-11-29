```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: tree with two nodes
    # Root 1: key=2, left=2, right=null, color=R
    # Node 2: key=1, left=null, right=null, color=B
    
    # Randomize slightly while preserving the construction structure
    # Root key: random in [2, 10]
    root_key = random.randint(2, 10)
    # Child key: must be < root_key (BST property), choose random in [1, root_key-1]
    child_key = random.randint(1, root_key - 1)
    
    n = 2
    root = 1
    
    # Build vertex data
    # Node 1: root, left child is node 2, right is null, color R
    # Node 2: leaf, both children null, color B
    
    lines = []
    lines.append(str(n))
    lines.append(str(root))
    lines.append(f"1 {root_key} 2 null R")
    lines.append(f"2 {child_key} null null B")
    
    data = "\n".join(lines) + "\n"
    
    # Ensure size constraints (no explicit limit given, but keep reasonable)
    assert len(data.encode()) <= 1024, "Test too large"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```