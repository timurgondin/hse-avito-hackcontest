```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: tree with 3 nodes where BST check is wrong
    # Root: key=3 (B), right child: key=5 (B), right child's left child: key=4 (R)
    # This tree is a valid BST: 3 < 4 < 5, but a buggy implementation using
    # get_max(right) <= node.key would fail (5 <= 3 is false)
    
    n = 3
    root = 1
    
    # Node 1: root, key=3, left=null, right=2, color=B
    # Node 2: key=5, left=3, right=null, color=B
    # Node 3: key=4, left=null, right=null, color=R
    
    nodes = [
        (1, 3, 'null', 2, 'B'),
        (2, 5, 3, 'null', 'B'),
        (3, 4, 'null', 'null', 'R')
    ]
    
    data = f"{n}\n{root}\n"
    for num, key, left, right, color in nodes:
        data += f"{num} {key} {left} {right} {color}\n"
    
    assert len(data.encode()) <= 1024
    print(data, end='')

if __name__ == "__main__":
    main()
```