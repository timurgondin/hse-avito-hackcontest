```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: tree with root (R) and one child (B)
    # Path through left child: 1 black node (child), path through right: 0 black nodes
    # Due to bug in dop: both paths counted as counter+0, missing +1 for NIL leaf
    
    # Build test case with N=2
    n = 2
    root = 1
    
    # Root: key=2, left=2, right=null, color=R
    # Child: key=1, left=null, right=null, color=B
    
    # Randomize keys slightly while preserving BST property
    # Root key must be > left child key
    root_key = random.randint(2, 100)
    left_key = root_key - random.randint(1, 50)
    
    # Ensure keys are positive
    left_key = max(1, left_key)
    
    data = f"{n}\n{root}\n"
    data += f"{root} {root_key} 2 null R\n"
    data += f"2 {left_key} null null B\n"
    
    # Verify constraints
    assert len(data.encode()) <= 1024  # reasonable size limit
    
    print(data)

if __name__ == "__main__":
    main()
```