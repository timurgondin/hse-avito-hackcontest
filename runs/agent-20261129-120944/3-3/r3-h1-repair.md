```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    class RNG:
        def __init__(self, s):
            self.state = s
        def next(self, lo, hi):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return lo + (self.state % (hi - lo + 1))
    
    rng = RNG(seed)
    
    # Build a tree that violates property 5 due to missing +1 for NIL
    # Construction: root (red) with left child (black leaf) and right child (NIL)
    # Path through left: 1 black (child)
    # Path through right: 0 black (only NIL, but code doesn't count it)
    # This should be caught by correct checker but fails in buggy version
    
    n = 2
    root = 1
    
    # Vertex 1: root, key=2, left=2, right=null, color=R
    # Vertex 2: leaf, key=1, left=null, right=null, color=B
    
    data = f"{n}\n{root}\n"
    data += "1 2 2 null R\n"
    data += "2 1 null null B\n"
    
    # Validate size constraint (no explicit limit given, but keep reasonable)
    assert len(data.encode()) <= 1024
    
    print(data)

if __name__ == "__main__":
    main()
```