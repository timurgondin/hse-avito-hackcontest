```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic worst-case: strictly increasing array of equal elements
    # This triggers the worst-case behavior described in the hypothesis
    # due to degenerate recursion tree (linear chain) and trie clearing overhead
    
    # Use seed to vary parameters slightly while preserving worst-case structure
    n = 200000
    x = (seed % 100000) + 1  # ensure x > 0
    
    # Build array of n identical positive numbers
    a = [x] * n
    
    # Format output: t=1 test case, n, then array
    data = f"1\n{n}\n{' '.join(map(str, a))}\n"
    
    # Verify size constraint (256 MiB = 268435456 bytes, but input is tiny)
    assert len(data.encode()) <= 10 * 1024 * 1024, "Output too large"
    
    sys.stdout.write(data)

if __name__ == "__main__":
    main()
```