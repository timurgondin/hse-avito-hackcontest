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
    
    # Generate worst-case for TLE hypothesis: n=200000, all zeros
    n = 200000
    a = [0] * n
    
    # Format output
    t = 1
    out_lines = [str(t)]
    out_lines.append(str(n))
    out_lines.append(' '.join(map(str, a)))
    
    data = '\n'.join(out_lines)
    # Ensure size constraint (no explicit limit given, but typical <= 1MB)
    assert len(data.encode()) <= 1024 * 1024, "Output too large"
    
    print(data)

if __name__ == "__main__":
    main()
```