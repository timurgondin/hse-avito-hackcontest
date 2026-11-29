```python
import sys
import random

def generate_test(seed):
    random.seed(seed)
    
    # Construction: all items have weight > M, so optimal answer is 0 (take nothing)
    # This triggers the bug: dp[0] = 0 is correct, but max(dp[1:]) fails (RE)
    
    # Choose M small enough (<= 10000) and N up to 100
    M = random.randint(1, 100)
    
    # Generate N items with weights > M (natural numbers, so weights >= M+1)
    N = random.randint(1, 100)
    weights = [random.randint(M + 1, 200) for _ in range(N)]
    costs = [random.randint(1, 100) for _ in range(N)]
    
    # Build input string
    data = f"{N} {M}\n"
    data += " ".join(map(str, weights)) + "\n"
    data += " ".join(map(str, costs)) + "\n"
    
    # Verify constraints
    assert 1 <= N <= 100
    assert 1 <= M <= 10000
    assert all(1 <= w <= 100 for w in weights) is False  # weights > M, M <= 100, so weights up to 200 is ok
    assert all(1 <= c <= 100 for c in costs)
    
    print(data, end='')

if __name__ == "__main__":
    seed = sys.argv[1]
    generate_test(seed)
```