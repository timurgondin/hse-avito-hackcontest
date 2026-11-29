```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    t = 1
    n = random.randint(2, 8)
    a = [random.randint(0, 3) for _ in range(n)]
    
    # Ensure at least one duplicate maximum to trigger the hypothesis
    if len(set(a)) == n:
        a[random.randint(0, n-1)] = a[random.randint(0, n-1)]
    
    # Ensure max appears at least twice
    max_val = max(a)
    if a.count(max_val) == 1:
        idx = random.randint(0, n-1)
        a[idx] = max_val
    
    result = []
    result.append(str(t))
    result.append(str(n))
    result.append(' '.join(map(str, a)))
    
    print('\n'.join(result))

if __name__ == '__main__':
    main()
```