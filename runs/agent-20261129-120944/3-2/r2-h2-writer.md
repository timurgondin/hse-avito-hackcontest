```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: tree with root (black) having one red child with one NIL child
    # This violates property 5: black-height mismatch
    # Example: root (B, key=1) with right child (R, key=2), right child has no children (both NIL)
    # Path 1: root -> NIL (left) -> black count = 1 (root) + 1 (NIL) = 2
    # Path 2: root -> right (R) -> NIL -> black count = 1 (root) + 1 (NIL) = 2 (but red node not counted)
    # Actually both paths have 2 black nodes, so need different construction
    
    # Better construction: root (B, key=2) with left child (B, key=1) and right child (R, key=3)
    # Left child (1) is leaf (both children NIL)
    # Right child (3) is leaf (both children NIL)
    # Black height from root: left path: root(B) + left(B) + NIL = 2+1=3? No, NIL is not counted in input
    # According to problem: "NIL-листья черные" but not in input, and typical approach is to count NIL as black
    # But problem says: "мы здесь будем придерживаться этого, но во входе она явна задана не будет"
    # So in correct solution, black height includes NIL (as black), but many wrong solutions don't
    
    # Construction from hypothesis: single node with color 'R' (violates root must be black)
    # But that's caught by root color check. Need case where red node has one NIL child and one real child
    
    # Let's build: 3 nodes
    # root (B, key=2) 
    #   left: (B, key=1) - leaf (both children null)
    #   right: (R, key=3) - has only left child (B, key=2.5) - leaf
    # But keys must be integers, so adjust
    
    # Simpler: 2 nodes
    # root (B, key=2) with left child (R, key=1) - leaf
    # Black heights: 
    #   left path: root(B) + left(R) + NIL = 1 (root) + 0 (red) + 1 (NIL) = 2
    #   right path: root(B) + NIL = 1 + 1 = 2
    # This is valid! So need violation of property 4 or 5
    
    # Violation of property 4: red node with red parent
    # root (R, key=2) with left child (R, key=1) - leaf
    # But root must be black, so this is caught by root check
    
    # Violation of property 5: different black heights
    # root (B, key=2)
    #   left: (B, key=1) - leaf
    #   right: (B, key=3) - has left child (B, key=2.5) - leaf
    # Black heights:
    #   left: root(B) + left(B) + NIL = 2 + 1 = 3? No, count black nodes on path including NIL
    #   Standard: count black nodes from node to leaf (including leaf NIL)
    #   So left path: root(B), left(B), NIL(B) -> 3 black nodes
    #   Right path: root(B), right(B), left_child(B), NIL(B) -> 4 black nodes
    # But wait, right child has a child, so right path is longer
    
    # Let's do:
    # root (B, key=2)
    #   left: (B, key=1) - leaf
    #   right: (B, key=3) - leaf
    # All black heights = 2 (root + NIL)
    # Now make right child red: (R, key=3) - leaf
    # Left path: root(B) + NIL = 2
    # Right path: root(B) + right(R) + NIL = 2 (root + NIL, red not counted)
    # Still same black height
    
    # To get black height violation:
    # root (B, key=2)
    #   left: (B, key=1) - leaf
    #   right: (B, key=3) - has left child (B, key=2.5) - leaf
    # Left path: root(B) + left(B) + NIL = 3
    # Right path: root(B) + right(B) + left_child(B) + NIL = 4
    # But this tree is not a BST because 2.5 < 3, but 2.5 > 2, so it's in right subtree, but left child of right child is fine
    
    # However, keys must be integers. So use:
    # root (B, key=3)
    #   left: (B, key=1) - leaf
    #   right: (B, key=5) - has left child (B, key=4) - leaf
    # Left path black count: 2 (root, left, NIL) -> 3
    # Right path: root, right, left_child, NIL -> 4
    # But wait, root(B) -> right(B) -> left_child(B) -> NIL(B): 4 black nodes
    # root(B) -> left(B) -> NIL(B): 3 black nodes
    # Violation!
    
    # Check BST: 
    #   left subtree of root(3): key=1 < 3 ✓
    #   right subtree of root(3): key=5 > 3 ✓
    #   left child of right(5): key=4, must be <5 and >3 ✓
    
    # Colors: all black, so no red-red violation
    # Root is black ✓
    # Leaves (NIL) are black (by definition) ✓
    # But black heights differ: 3 vs 4
    
    # So test case:
    # N=3, root=1
    # 1 3 2 3 B
    # 2 1 null null B
    # 3 5 4 null B
    # 4 4 null null B
    
    # Wait, N=4, not 3. Let's recount:
    # 4 nodes: 1,2,3,4
    
    # But problem says: "If N = 0, then input ends. Otherwise next line is root (1<=root<=N)"
    # Then N lines of vertex descriptions
    
    # So for N=4:
