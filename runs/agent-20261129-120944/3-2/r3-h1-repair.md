```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    class RNG:
        def __init__(self, s):
            self.state = s
        def next(self):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return self.state
    rng = RNG(seed)
    
    # Generate worst-case for TLE: chain of 10^5 nodes
    n = 100000
    root = 1
    
    # Build chain: i has right child i+1, left child null
    # Keys increasing: key[i] = i
    # Colors: all black to avoid red-red violation, but path count will fail
    # Path from root to leaf (node n) has n black nodes (including root), but no NIL counted
    # So all paths have same count (n), but we'll make another branch to expose error
    
    # Actually, to trigger the bug: create two paths with different lengths
    # Path 1: root -> ... -> node n (length n)
    # Path 2: root -> left child (node n+1) -> NIL (length 1)
    # But n+1 exceeds n, so we need to use existing nodes
    
    # Instead: create tree with root, left child (real), right child (real)
    # Left subtree: chain of length k
    # Right subtree: chain of length m, k != m
    # All black nodes -> black count along paths = depth (without NIL)
    # But with NIL, counts should be depth+1, so if k != m, counts differ -> NO
    
    # For TLE: make chain of 10^5 nodes (worst for DFS)
    # But validator requires first line: N root, then N lines
    
    # Let's make N=100000, root=1, chain: i.right = i+1, i.left = null
    # Keys: key[i] = i
    # Colors: all 'B'
    # This is valid BST, all black, so satisfies all properties except:
    # Path from root to NIL via left of node 1: 1 black (root) + 1 (NIL) = 2
    # Path from root to NIL via right of node 100000: 100000 black + 1 (NIL) = 100001
    # So should be NO
    
    # But bug: doesn't count NIL, so path counts: 1 and 100000 -> different -> NO (correct)
    # To get YES in buggy solution: make all paths same length without NIL
    
    # Better: make balanced tree with all black nodes -> all paths same length
    # Then buggy solution says YES (wrong), correct says YES (correct) -> not WA
    
    # To get WA: need paths same length without NIL, but different with NIL
    # Impossible: if depths equal, then depths+1 equal
    
    # So need red nodes: make a red node whose parent is black, but path counts differ
    # Actually, the bug is: doesn't add 1 for NIL, so black count = depth (number of internal nodes)
    # To have same depth but different black count: impossible
    
    # Re-read bug description: "collector = counter + addition + 1" vs "counter only"
    # So correct: black_count = internal_black + 1 (for NIL)
    # Buggy: black_count = internal_black
    
    # To get WA: need two paths where internal_black differs, but internal_black+1 same -> impossible
    
    # Actually: bug is that NIL is not counted, so for path ending at NIL, black count = number of black internal nodes on path
    # Correct: black count = number of black internal nodes + 1 (for NIL)
    
    # So if all internal nodes black, path length = depth (internal nodes) vs depth+1 (correct)
    # To have same count in buggy solution but different in correct: need paths with same depth but different black internal count? No
    
    # The only way: make one path have more black internal nodes, but same total in buggy (depth), but correct adds 1 so difference remains
    
    # Actually, the bug causes all counts to be off by 1, so relative differences preserved
    # So if correct says YES (all paths equal), buggy also says YES
    # If correct says NO, buggy also says NO
    
    # Then why WA? Because of the example: root (B), right child (R), both children of right child are NIL
    # Path 1: root -> left NIL: black count = 1 (root) + 1 (NIL) = 2
    # Path 2: root -> right -> right NIL: black count = 1 (root) + 0 (right is red) + 1 (NIL) = 2
    # So should be YES
    
    # B