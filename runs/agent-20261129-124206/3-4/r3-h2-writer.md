```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: root (black) with one red child (right), left is null
    # Key[1] < Key[2] to satisfy BST property
    # Property 4: red node (2) has black parent (1) -> OK
    # But property 5 fails: path to left NIL has 2 black nodes (root + NIL), 
    # path to right child has 1 black node (root) + 0 (red child) = 1 black node (missing the NIL leaf)
    
    n = 2
    root = 1
    
    # Keys: root key < right child key
    key1 = random.randint(1, 100)
    key2 = key1 + random.randint(1, 100)
    
    # Build test data
    lines = []
    lines.append(f"{n} {root}")
    lines.append(f"1 {key1} null 2 B")
    lines.append(f"2 {key2} null null R")
    
    data = "\n".join(lines) + "\n"
    assert len(data.encode()) <= 1024  # well under any reasonable limit
    print(data, end="")

if __name__ == "__main__":
    main()
```