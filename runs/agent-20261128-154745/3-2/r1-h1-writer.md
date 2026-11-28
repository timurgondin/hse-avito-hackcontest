```python
import sys

def main():
    seed = int(sys.argv[1])
    n = 1000
    k = 10
    
    # Build deterministic worst-case: names with long common prefixes to maximize
    # number of comparisons in O(n^3) approach (slice_max inside double loop)
    # We create n names where each name[i] = 'a' * (2000 - i) + chr(ord('b') + i)
    # This ensures many overlapping prefixes and maximizes work in naive LCP max computation
    
    names = []
    for i in range(n):
        prefix_len = 2000 - i
        if prefix_len < 0:
            prefix_len = 0
        name = 'a' * prefix_len + chr(ord('b') + i % 26)
        names.append(name)
    
    # Ensure all names are distinct and valid
    assert len(names) == len(set(names))
    
    # Build sequence of files to edit: use all files in order to maximize transitions
    # and force many LCP computations
    files = list(range(1, k + 1))
    
    # Construct input
    data = []
    data.append(str(n))
    data.extend(names)
    data.append(str(k))
    data.append(' '.join(map(str, files)))
    
    # Verify size constraints (optional but safe)
    total_bytes = sum(len(s) + 1 for s in data) - 1  # -1 because last line doesn't need extra \n
    assert total_bytes <= 256 * 1024 * 1024  # 256 MiB
    
    print('\n'.join(data))

if __name__ == '__main__':
    main()
```