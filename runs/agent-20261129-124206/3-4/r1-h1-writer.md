```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 100000
    # Build a degenerate BST (right-only chain) with increasing keys
    # Root is 1, each node i has right child i+1, no left children
    # Keys: node i has key = i (strictly increasing along the chain)
    # Colors: alternating R/B starting with B for root to satisfy property 3 & 4
    # All leaves (null children) are implicitly black NIL nodes
    
    # Generate colors: root (1) is B, then alternate R/B
    colors = ['B' if (i % 2 == 0) else 'R' for i in range(n)]
    
    # Build vertex descriptions
    lines = []
    for i in range(1, n + 1):
        key = i
        left = 'null'
        right = str(i + 1) if i < n else 'null'
        color = colors[i - 1]
        lines.append(f"{i} {key} {left} {right} {color}")
    
    # Construct full input
    data = f"{n} 1\n" + "\n".join(lines) + "\n"
    
    # Verify size constraints (memory limit: 256 MiB = 268435456 bytes)
    assert len(data.encode()) <= 268435456, "Output too large"
    
    print(data, end='')

if __name__ == '__main__':
    main()
```