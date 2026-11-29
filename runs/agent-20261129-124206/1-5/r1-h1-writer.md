```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA: n >= 2, unsorted array
    # Mechanism: when merging, uses 'a[ix]' instead of 'a1[ix]'
    # Simplest counterexample: n=2, [2,1]
    # But to make it robust across seeds, generate systematically
    
    n = random.randint(2, 10)  # small n to ensure clear failure
    a = list(range(1, n+1))
    random.shuffle(a)
    
    # Ensure it's not already sorted
    while a == sorted(a):
        random.shuffle(a)
    
    data = f"{n}\n" + " ".join(map(str, a))
    print(data)

if __name__ == "__main__":
    main()
```