```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random generator
    class RNG:
        def __init__(self, s):
            self.state = s
        def next(self):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return self.state
    rng = RNG(seed)
    
    # Construction for WA: red node with exactly one black child (other is NIL)
    # Tree: root 1 (key=2, left=2, right=null, color=R), vertex 2 (key=1, left=null, right=null, color=B)
    n = 2
    root = 1
    
    # Build vertex descriptions
    vertices = []
    # Vertex 1: root, red, left child is 2, right is null
    vertices.append(f"1 2 2 null R")
    # Vertex 2: black, both children null
    vertices.append(f"2 1 null null B")
    
    # Format output
    data = f"{n}\n{root}\n"
    data += "\n".join(vertices)
    
    # Ensure size constraint (no explicit limit given, but keep reasonable)
    assert len(data.encode()) <= 1024, "Input too large"
    
    print(data)

if __name__ == "__main__":
    main()
```