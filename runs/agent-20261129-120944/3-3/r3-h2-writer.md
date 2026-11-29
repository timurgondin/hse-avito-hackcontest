```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA on BST property violation deeper than direct children
    # Root: 1 (key=5, color=B, left=2)
    # Node 2: key=3, color=B, right=3
    # Node 3: key=6, color=B, left=null, right=null
    # BST violation: 6 > 5 but 6 is in left subtree of 5
    
    # Randomize slightly: shift keys by small delta while preserving violation
    base = random.randint(1, 100)
    keys = [base + 5, base + 3, base + 6]  # root, node2, node3
    
    n = 3
    root = 1
    
    lines = [str(n)]
    lines.append(str(root))
    
    # Node 1 (root)
    lines.append(f"1 {keys[0]} 2 null B")
    # Node 2
    lines.append(f"2 {keys[1]} null 3 B")
    # Node 3
    lines.append(f"3 {keys[2]} null null B")
    
    data = "\n".join(lines) + "\n"
    assert len(data.encode()) <= 1024
    print(data, end='')

if __name__ == "__main__":
    main()
```