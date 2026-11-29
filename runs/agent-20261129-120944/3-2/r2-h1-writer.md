```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: root key=3 (B), right son key=5 (B), 
    # right son's left son key=4 (R), all other subtrees are NIL
    n = 3
    root = 1
    
    # Assign keys to satisfy BST property: left < root < right
    # root (1): key=3, right child (2): key=5, right's left child (3): key=4
    # This gives: 3 < 4 < 5, so BST is valid
    
    # Colors: root black, right child black, right's left child red
    # Check properties:
    # 1. BST: 4 < 3? No! Wait, we need left < node < right for each node
    # For root (key=3): left subtree empty, right subtree has keys 4,5
    #   Need: 3 < min(right subtree) = 4 → OK
    # For node 5 (key=5): left subtree has key=4
    #   Need: 4 < 5 → OK
    # So BST is valid
    
    # Colors: root (1) = B, node (2) = B, node (3) = R
    # Property 3: root is black → OK
    # Property 4: red node (3) has black parent (2) → OK
    # Property 5: black-height from root:
    #   Path to left NIL: 1 black (root)
    #   Path to right's left's left NIL: root(B) → 5(B) → 4(R) → NIL(B): 2 blacks
    #   Path to right's left's right NIL: root(B) → 5(B) → 4(R) → NIL(B): 2 blacks
    #   Path to right's right NIL: root(B) → 5(B) → NIL(B): 2 blacks
    # Black heights differ (1 vs 2) → violates property 5
    
    # Let's fix black height: make root black, node 5 black, node 4 black
    # But then red property: if node 4 is black, no red nodes → OK
    # Black heights: all paths have 2 black nodes (root, node5, and NILs)
    # Path to left NIL: root(B) → NIL(B): 2 blacks
    # Path to right's left's left NIL: root(B) → 5(B) → 4(B) → NIL(B): 3 blacks
    # Still not equal!
    
    # Let's make root black, node 5 red, node 4 black
    # Property 4: red node 5 has black parent (root) → OK
    # Black heights:
    #   Left: root(B) → NIL(B): 1 black
    #   Right: root(B) → 5(R) → 4(B) → NIL(B): 2 blacks (root and 4)
    # Still not equal!
    
    # The simplest fix: make all nodes black
    # Then property 4 is trivially satisfied (no red nodes)
    # Black heights:
    #   Left: root(B) → NIL(B): 2 blacks (root + NIL)
    #   Right: root(B) → 5(B) → 4(B) → NIL(B): 4 blacks
    # Still not equal!
    
    # Actually, in standard definition, NIL nodes are counted as black
    # So path length includes the NIL leaf
    # Let's count only internal nodes for black-height (common in some definitions)
    # Or more commonly: count black nodes on path excluding the starting node but including NIL
    
    # Let's use the standard: count black nodes on path from node to leaf (including leaf)
    # Path to left NIL: root(B) → NIL(B): 2 black nodes
    # Path to right's left's left NIL: root(B) → 5(B) → 4(B) → NIL(B): 4 black nodes
    
    # To fix black height, we need all paths to have same black count
    # Let's make node 5 black, node 4 black, and root black
    # Then left path: 2 blacks (root, NIL)
    # Right paths: 4 blacks (root, 5, 4, NIL)
    
    # Alternative: make root black, node 5 black, node 4 red
    # Left path: root(B) → NIL(B): 2 blacks
    # Right paths: root(B) → 5(B) → 4(R) → NIL(B): 3 blacks (root, 5, NIL)
    
    # The only way to make black heights equal is to have same number of black nodes
    # Let's make the tree have only root and right child (no left child of right)
    # But hypothesis says we need 3 nodes
    
    # Let's reconsider: maybe the hypothesis construction is about BST check bug
    # The bug is checking max(right) <= node.key instead of min(right) > node.key
    # For our tree: root key=3, right subtree max=5, 5 <= 3 is false → WA
    # But BST is valid because min(right)=4 > 3
    
    # So we need: root key=3, right child key=5, right's left child key=4
    # BST valid: 3 < 4 < 5
    # max(right subtree) = 5, and 5 <= 3 is false, so buggy check fails
    
    # For black-height, let's make all nodes black
    # Then property 4 is satisfied (no red nodes)
    # Black heights (counting black nodes including NIL):
    #   Left: root(B) → NIL(B): 2
    #   Right: root(B) → 5(B) → 4(B) → NIL(B): 4
    # Still not equal!
    
    # Let's make root black, node 5 black, node 4 black, but remove node 4's children
    # Actually, node 4 is a leaf in our tree (its children are NIL)
    # So paths are:
    #   root → left NIL: 2 blacks
    #   root → 5 → 4 → left NIL: 4 blacks
    #   root → 5 → 4 → right NIL: 4 blacks
    #   root → 5 → right NIL: 3 blacks
    
    # To fix, let's make node 5 red
    # Then black heights:
    #   root → left NIL: 2 blacks (root, NIL)
    #   root → 5(R) → 4(B) → NIL: 3 blacks (root, 4, NIL)
    #   root → 5(R)