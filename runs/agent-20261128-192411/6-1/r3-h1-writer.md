```python
import sys
import random

def main():
    seed = int(sys.argv[1])
    random.seed(seed)
    
    # Construction for WA hypothesis: M = k (any k >= 1), a_0 = K (K >= k, e.g., 10^9),
    # a_1 = 1, others >= 1. Optimal is 1 ruble for K >= k seconds, but buggy greedy might
    # pick card with time=1, cost=2 first, accumulating pre_ans = 2*k before T becomes 0.
    
    # Choose k in [1, 10^9]
    k = random.randint(1, 10**9)
    
    # Build a_i array: a_0 = K (large), a_1 = 1, others >= 1
    a = [0] * 31
    K = 10**9  # large enough to cover k
    a[0] = K
    a[1] = 1
    for i in range(2, 31):
        a[i] = random.randint(1, 10**9)
    
    # Output test
    print(k)
    print(" ".join(map(str, a)))

if __name__ == "__main__":
    main()
```