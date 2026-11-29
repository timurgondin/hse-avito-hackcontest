```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction from hypothesis: two vertices connected by multiple parallel edges
    # S=1, T=2, and we generate k parallel edges between 1 and 2
    # All edges should be non-redundant (each participates in some shortest path)
    # Correct answer: 0 (no redundant edges)
    # Wrong solution will mark only one edge as used -> answer = k-1
    
    n = 2
    # Generate between 2 and 100000 edges (within constraints)
    m = random.randint(2, min(100000, 10**5))
    
    edges = []
    for _ in range(m):
        edges.append((1, 2))
    
    s, t = 1, 2
    
    # Build input data
    data = f"{n} {m}\n"
    for u, v in edges:
        data += f"{u} {v}\n"
    data += f"{s} {t}\n"
    
    # Ensure size constraints (no explicit limit given, but keep reasonable)
    assert len(data.encode()) <= 2 * 1024 * 1024  # well under 256 MiB memory
    
    print(data, end='')

if __name__ == '__main__':
    main()
```