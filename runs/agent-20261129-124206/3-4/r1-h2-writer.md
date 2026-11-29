```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: tree with one red node having one black child and one NIL child
    # This violates property 4: red node must have black children (both must be black if exist)
    # But the buggy solution only checks existing children, not that both children (if exist) are black
    
    # We'll create a tree with 2 nodes: root (red) and one black child
    # Root has left child = black node, right child = null (NIL)
    # This should be invalid because red node has a black child (which is fine) but the bug is elsewhere
    # Actually, per hypothesis: the bug is that DFS doesn't count the black NIL leaf in black-height
    
    # Let's construct a tree where the black-height check fails due to not counting NIL leaves
    # Example: single red node with two black children (both leaves)
    # Path to each leaf should have 2 black nodes: the leaf itself (black) + the black NIL
    # But if the buggy solution doesn't count the black NIL, it will count only 1 black node per path
    
    # Actually, per hypothesis: the bug is that DFS doesn't account for the black NIL leaf
    # So we need a tree where the black height should be the same for all paths, but due to not counting NIL,
    # it appears different
    
    # Simpler: a tree with one red node with one black child (other child is NIL)
    # Root: red, key=1, left=2, right=null
    # Node 2: black, key=0, left=null, right=null
    # Paths:
    #   left path: root (red) -> node2 (black) -> NIL (black) => 2 black nodes
    #   right path: root (red) -> NIL (black) => 1 black node
    # So black heights differ: should be NO
    
    # But the buggy solution might not count the NIL leaf, so:
    #   left path: root (red) -> node2 (black) => 1 black node
    #   right path: root (red) => 0 black nodes
    # Still different, so still NO
    
    # Let's try a tree that passes the buggy solution but fails the correct one
    # The hypothesis says: "дерево с красной вершиной, у которой один из детей — NIL (null), а другой — черный"
    # And the mechanism: "в dfs не учитывает черный NIL-лист, поэтому количество черных узлов на пути будет на 1 меньше"
    
    # So we need a tree where:
    # - All paths have the same black height if we count NIL leaves
    # - But the buggy solution (not counting NIL) sees different black heights
    
    # Example: perfect tree of height 2 (3 levels including root)
    # Root: black, left and right children: red
    # Each red child has two black children (leaves)
    # Paths:
    #   root (black) -> left (red) -> left-left (black) -> NIL (black) => 3 black nodes
    #   root (black) -> left (red) -> left-right (black) -> NIL (black) => 3 black nodes
    #   ... all paths have 3 black nodes
    # But if we don't count NIL, then:
    #   root (black) -> left (red) -> left-left (black) => 2 black nodes
    #   root (black) -> left (red) -> left-right (black) => 2 black nodes
    # Still same...
    
    # Let's try a tree where one path is shorter (but still valid with NIL counting)
    # Root: black
    # Left child: black leaf (so path: root (black) -> leaf (black) -> NIL (black) => 3 black)
    # Right child: red node with two black leaves
    #   root (black) -> red (red) -> black leaf (black) -> NIL (black) => 3 black
    # So black heights are equal (3)
    # Without counting NIL:
    #   left path: root (black) -> leaf (black) => 2 black
    #   right path: root (black) -> red (red) -> black leaf (black) => 2 black
    # Still same...
    
    # The key insight: the hypothesis says the bug is in the "red node must have black children" check
    # Specifically: "красная вершина не может иметь красного сына" делается только для существующих сыновей,
    # но не проверяется, что оба сына (если существуют) не красные
    # Wait, that doesn't make sense. Let me re-read.
    
    # "в inorder проверка «красная вершина не может иметь красного сына» делается только для существующих сыновей"
    # So if a red node has one child that is black and one child that is NIL (null), the check passes
    # But the real issue is the black-height calculation not counting the black NIL leaf
    
    # Let's construct a tree where:
    # - Root is black
    # - Root has one black child (node2) and one red child (node3)
    # - Node2 is a black leaf (so its children are null)
    # - Node3 has two black children (node4 and node5)
    # Now check red node property: node3 is red, its children (node4, node5) are black -> OK
    # Check black height:
    #   Path to node2's NIL: root (black) -> node2 (black) -> NIL (black) => 3 black
    #   Path to node4's NIL: root (black) -> node3 (red) -> node4 (black) -> NIL (black) => 3 black
    #   Path to node5's NIL: root (black) -> node3 (red) -> node5 (black) -> NIL (black) => 3 black
    # So it's valid (YES)
    
    # But if the buggy solution doesn't count the NIL leaf, then:
    #   Path to node2: root (black) -> node2 (black) => 2 black
    #   Path to node4: root (black) -> node3 (red) -> node4 (black) => 2 black
    # Still same...
    
    # Let's try a tree where one path has an extra black node due to NIL counting
    # Root: black
    # Left child: red node with two black children (so path length 3 black with NIL)
    # Right child: black leaf (path length 2 black without NIL, 3 with NIL)
    # Wait, that's the same as before...
