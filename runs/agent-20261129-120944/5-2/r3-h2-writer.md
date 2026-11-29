```python
import sys

def main():
    seed = int(sys.argv[1])
    # Deterministic worst-case for hypothesis 2: array of identical positive elements
    # This triggers O(n^2) behavior in the described solution due to degenerate recursion
    # and full trie clearing per level.
    n = 200000
    c = 1  # positive element < 2^18
    
    # Build test data
    t = 1
    data_lines = [str(t)]
    data_lines.append(str(n))
    data_lines.append(' '.join([str(c)] * n))
    
    data = '\n'.join(data_lines) + '\n'
    
    # Verify constraints
    assert len(data.encode()) <= 2 * 1024 * 1024  # 2 MiB limit
    
    sys.stdout.write(data)

if __name__ == '__main__':
    main()
```