```python
import sys

def main():
    seed = int(sys.argv[1])
    # Construct a tree violating property 5: root black, only right child (black leaf), left is NIL
    # Path through left NIL: 1 black node (NIL)
    # Path through right child: 2 black nodes (child + its NIL children)
    # But code incorrectly assumes both paths have depth 1 due to stub handling
    
    n = 2
    root = 1
    lines = []
    # Node 1: root, black, only right child (node 2), left is null
    lines.append(f"1 10 null 2 B")
    # Node 2: black leaf (both children null)
    lines.append(f"2 20 null null B")
    
    data = f"{n} {root}\n" + "\n".join(lines)
    assert len(data.encode()) <= 1024
    print(data)

if __name__ == "__main__":
    main()
```