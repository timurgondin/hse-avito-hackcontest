```python
import sys
import math

def main():
    seed = int(sys.argv[1])
    # Deterministic pseudo-random generator
    def rng():
        nonlocal seed
        seed = (seed * 1103515245 + 12345) & 0x7FFFFFFF
        return seed
    
    n = 1200
    coords = []
    # Generate n distinct points in [-10^4, 10^4] with integer coordinates
    used = set()
    while len(coords) < n:
        x = (rng() % 20001) - 10000
        y = (rng() % 20001) - 10000
        if (x, y) not in used:
            used.add((x, y))
            coords.append((x, y))
    
    # Build the worst-case input for the TLE mechanism: many distinct distances
    # The mechanism relies on ~720k unique distances, which random integer points provide with high probability
    
    # Format output
    lines = [str(n)]
    for x, y in coords:
        lines.append(f"{x} {y}")
    
    data = "\n".join(lines) + "\n"
    assert len(data.encode()) <= 256 * 1024 * 1024  # well under memory limit
    print(data, end='')

if __name__ == "__main__":
    main()
```