```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: 4-node tree violating property 4 (no red-red parent-child)
    # root (black), left child (red) with right child (red), right child (black)
    # Keys: root=4, left=2, right=6, right-child-of-left=3 (satisfies BST: 2<3<4<6)
    
    n = 4
    root_num = 1
    nodes = [
        (1, 4, 2, 3, 'B'),  # root: key=4, left=2, right=3, color=B
        (2, 2, 'null', 4, 'R'),  # left child: key=2, right=4, color=R
        (3, 6, 'null', 'null', 'B'),  # right child: key=6, color=B
        (4, 3, 'null', 'null', 'R')   # right child of node 2: key=3, color=R
    ]
    
    # Build input string
    data = f"{n}\n{root_num}\n"
    for num, key, left, right, color in nodes:
        data += f"{num} {key} {left} {right} {color}\n"
    
    # Ensure output fits in memory limits (well under 256 MiB)
    assert len(data.encode()) <= 1024 * 1024, "Output too large"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```