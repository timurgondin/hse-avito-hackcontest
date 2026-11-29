```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: tree where red node has red child (violates property 4)
    # Root is black, has red right child, which has red right child
    # Keys form valid BST: 0 < 1 < 2
    
    n = 3
    root = 1
    
    # Vertex 1: black root with key 1, right child = 2
    # Vertex 2: red node with key 0, right child = 3 (violates BST? No, we need BST)
    # Let's fix: root key = 2, left child key = 1, right child key = 3
    # But we need red-red violation: make node 2 red, node 3 red
    
    # Better: root (1) key=2, black; right child (2) key=3, red; right child of 2 is (3) key=4, red
    # BST: 2 < 3 < 4 ✓
    # Property 4 violation: red node 2 has red child 3
    
    # Let's build:
    # 1: key=2, left=null, right=2, color=B
    # 2: key=3, left=null, right=3, color=R
    # 3: key=4, left=null, right=null, color=R
    
    # But need to ensure root is black (property 3) and leaves are black (NILs are black by def)
    
    # Adjust: make node 3 black? No, we want red-red violation.
    # So node 2 (red) has red child 3 -> violation.
    
    # Let's construct exactly:
    # n=3, root=1
    # 1 2 null 2 B
    # 2 3 null 3 R
    # 3 4 null null R
    
    # Wait: BST check: for node 1 (key=2), right subtree must have keys > 2. 
    # Node 2 has key=3 > 2 ✓, node 3 has key=4 > 2 ✓
    # For node 2 (key=3), right subtree must have keys > 3. Node 3 has key=4 > 3 ✓
    
    # But property 4: red node 2 has red child 3 -> violation.
    # Our buggy checker only checks that red node's parent is black, not that red node's children are black.
    
    # Let's make sure all properties except 4 hold:
    # 1. BST: yes
    # 2. Colors: yes
    # 3. Root (1) is black, leaves (NILs) are black by def ✓
    # 4. Red node 2 has red child 3 -> violation ✓
    # 5. Black height: 
    #    Path 1->2->3->NIL: black nodes = 1 (root) + 0 (node2 red) + 0 (node3 red) = 1? 
    #    Wait: black count includes only black nodes. 
    #    Path 1->2->3->NIL: nodes 1 (B), 2 (R), 3 (R), NIL (B by def) -> black count = 2 (1 and NIL)
    #    Path 1->NIL (left): 1 (B), NIL (B) -> black count = 2 ✓
    
    # So black height is consistent (2), but property 4 is violated.
    
    # Build test
    data = f"{n}\n{root}\n"
    data += "1 2 null 2 B\n"
    data += "2 3 null 3 R\n"
    data += "3 4 null null R\n"
    
    # Verify size constraint (no explicit limit given, but keep it small)
    assert len(data.encode()) <= 1024
    
    print(data, end='')

if __name__ == "__main__":
    main()
```