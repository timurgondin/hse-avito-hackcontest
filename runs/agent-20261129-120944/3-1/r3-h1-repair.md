```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    class RNG:
        def __init__(self, s):
            self.state = s
        def next(self, lo=0, hi=10**9):
            self.state = (self.state * 1103515245 + 12345) & 0x7FFFFFFF
            return lo + (self.state % (hi - lo + 1))
    
    rng = RNG(seed)
    
    # Construction for WA on BST property: global violation but local checks pass
    # n=4, root=1
    # Node 1: key=5, left=2, right=3, color=B
    # Node 2: key=3, left=null, right=4, color=B
    # Node 3: key=7, left=null, right=null, color=B
    # Node 4: key=6, left=null, right=null, color=R
    
    n = 4
    root = 1
    
    nodes = [
        (1, 5, 2, 3, 'B'),
        (2, 3, 'null', 4, 'B'),
        (3, 7, 'null', 'null', 'B'),
        (4, 6, 'null', 'null', 'R')
    ]
    
    # Build output
    data = f"{n}\n{root}\n"
    for num, key, left, right, color in nodes:
        data += f"{num} {key} {left} {right} {color}\n"
    
    # Ensure size constraint (no explicit limit given, but keep reasonable)
    assert len(data.encode()) <= 1024, "Output too large"
    
    print(data, end='')

if __name__ == "__main__":
    main()
```