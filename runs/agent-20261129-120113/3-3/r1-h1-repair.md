```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random using seed
    state = seed
    def rand():
        nonlocal state
        state = (state * 1103515245 + 12345) & 0x7FFFFFFF
        return state
    
    # Generate valid test: N=2, root=1, with red node having one black child and one NIL
    # This triggers the bug described in the hypothesis
    n = 2
    root = 1
    
    # Vertex 1: key=2, left=2, right=null, color=R
    # Vertex 2: key=1, left=null, right=null, color=B
    
    # Build output
    lines = []
    lines.append(f"{n} {root}")
    lines.append(f"1 2 2 null R")
    lines.append(f"2 1 null null B")
    
    data = "\n".join(lines) + "\n"
    # Ensure size constraint (no explicit limit given, but keep it minimal)
    assert len(data.encode()) <= 1024, "Output too large"
    print(data, end='')

if __name__ == "__main__":
    main()
```