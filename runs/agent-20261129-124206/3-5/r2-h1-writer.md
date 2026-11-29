```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: root is black, has only right child (left is NIL), right child is black leaf
    # For buggy code: ld=1 (stub for missing left child), rd=1 (stub for right child's NIL)
    # But actual black depths: left path = 1 (root->NIL), right path = 2 (root->right->NIL)
    # So should be NO, but buggy code may output YES if it doesn't account for root's color
    
    n = 2
    root = 1
    
    # Root (black) with only right child
    # Key: root=2, right child=3 (so BST: 2 < 3)
    # Left child is null (NIL), right child is node 2
    
    # Node 1: root, black, key=2, left=null, right=2
    # Node 2: black leaf, key=3, left=null, right=null
    
    # Black depth calculation:
    # Left path (root->NIL): 1 (just NIL, but root is black so should be 1+1=2? No: path includes root and NIL)
    # Actually: path from root to NIL through left: root (black) -> NIL (black) => 2 black nodes
    # Path through right: root (black) -> node2 (black) -> NIL (black) => 3 black nodes
    
    # Wait, let's recalculate properly:
    # Property 5: all paths from a node to leaves (NIL) have same number of black nodes
    # For root: 
    #   left path: root (B) -> NIL (B) => 2 black nodes
    #   right path: root (B) -> node2 (B) -> NIL (B) => 3 black nodes
    # So this should be NO (invalid)
    
    # But the bug description says: "ld = 1" and "rd = 1" for missing/leaf children
    # If code does: for missing child, depth = 1 (just NIL), and for real child that is leaf:
    #   depth = 1 (for its NIL) + (child color == B ? 1 : 0) = 1 + 1 = 2
    # Then compares 1 vs 2 -> correctly detects imbalance? 
    # But description says: "не учитывается, что NIL — черная, и путь через NIL должен добавлять +1"
    # So maybe buggy code does: depth = 0 for NIL, then adds 1 for current node if black
    
    # Let's follow the construction exactly as described:
    # "глубина левого пути (через NIL) = 1 (только NIL)" -> implies they count only NIL as depth 1
    # "глубина правого пути (через правого сына) = 2 (лист + NIL)" -> leaf (1) + NIL (1) = 2
    # So they count black nodes in the path excluding the starting node? Or including?
    
    # To match the bug description, we need:
    # - Left path (root->NIL): should be counted as 1 (just NIL)
    # - Right path (root->right->NIL): should be counted as 2 (right node + NIL)
    # But actual black nodes: 
    #   left: root(B) + NIL(B) = 2
    #   right: root(B) + right(B) + NIL(B) = 3
    # So if buggy code counts only from child down (not including current node), then:
    #   left: 1 (NIL)
    #   right: 1 (right node is black, so 1 + 1 for its NIL = 2)
    # Then compares 1 vs 2 -> should detect imbalance.
    
    # The bug description says: "в коде считает левую глубину как ld = 1 и не учитывает, что для левого пути нужно добавить цвет корня"
    # So the buggy code probably does:
    #   depth(node) = 
    #       if node is None: return 0
    #       else: return (1 if node.color == 'B' else 0) + depth(child)
    # But for missing child, it returns 1 instead of 0? Or returns 0 for None but then doesn't add current node's color?
    
    # Let's create a tree where:
    # - Root is black
    # - Root has only right child (left is NIL)
    # - Right child is black leaf
    # - Keys: root.key = 2, right.child.key = 3 (so BST valid)
    
    # If buggy code does:
    #   def count(node):
    #       if node is None: return 1  # stub for NIL
    #       ld = count(left) if left else 1
    #       rd = count(right) if right else 1
    #       if ld != rd: return -1
    #       return ld + (1 if node.color == 'B' else 0)
    #
    # Then for root:
    #   left is None -> ld = 1
    #   right exists -> rd = count(right)
    #       for right (black leaf): 
    #           left=None -> 1, right=None -> 1, so rd = 1 + 1 = 2
    #   so ld=1, rd=2 -> ld != rd -> returns -1 (invalid) -> outputs NO (correct)
    #
    # But if buggy code does:
    #   if node is None: return 0
    #   ld = count(left) if left else 1  # BUG: should be count(None) = 0
    #   rd = count(right) if right else 1
    #   ...
    # Then for root:
    #   left=None -> ld = 1 (bug!)
    #   right exists -> rd = count(right) = (0 for its children) + 1 (black) = 1
    #   ld=1, rd=1 -> equal, then returns 1 + 1 = 2
    # So outputs YES (wrong!)
    
    # So we need: root has only one child, and the buggy code treats missing child as depth=1 instead of 0
    
    # Let's build exactly that:
    # n=2, root=1
    # Node 1: key=2, left=null, right=2, color=B
    # Node 2: key=3, left=null, right=null, color=B
    
    # Keys must satisfy BST: 2 < 3, and left subtree of 2 is empty, so OK
    
    # This should be invalid (black depths: left