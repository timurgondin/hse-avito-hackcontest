```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction: n >= 2, root color = 'R', and tree[0].color may be 'B' by chance
    # We'll use n=2 to minimize size while satisfying the condition
    n = 2
    root = 1
    
    # Vertex 1 (root): key=10, left=2, right=null, color=R
    # Vertex 2: key=5, left=null, right=null, color=B
    # This violates property 3 (root must be black), so correct answer is NO
    
    # Build the test case
    lines = []
    lines.append(str(n))
    if n > 0:
        lines.append(str(root))
        # Vertex 1
        lines.append(f"1 10 2 null R")
        # Vertex 2
        lines.append("2 5 null null B")
    
    data = "\n".join(lines) + "\n"
    assert len(data.encode()) <= 1024  # well under any reasonable limit
    print(data, end='')

if __name__ == "__main__":
    main()
```