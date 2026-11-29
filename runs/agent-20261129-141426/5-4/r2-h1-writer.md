```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for trigger: long prefix of max value (2^18-1), then non-zero element
    # To ensure WA in solution with j <= min(n, i+7500), we need prefix length > 7500
    # Let's make prefix length = 7501 + random(0, 100), and total n = prefix + 2
    
    prefix_len = 7501 + random.randint(0, 100)
    n = prefix_len + 2
    max_val = (1 << 18) - 1  # 262143
    
    # Build array: prefix of max_val, then one non-zero, then zero
    a = [max_val] * prefix_len + [random.randint(1, max_val)] + [0]
    
    # Ensure n <= 200000 as per constraints
    if n > 200000:
        # Truncate if needed (shouldn't happen with our params, but safety)
        a = a[:200000]
        n = len(a)
    
    # Format output
    t = 1
    lines = [str(t)]
    lines.append(str(n))
    lines.append(" ".join(map(str, a)))
    
    print("\n".join(lines))

if __name__ == "__main__":
    main()
```