```python
import sys

def fib_up_to(limit):
    a, b = 1, 1
    while b <= limit:
        a, b = b, a + b
    return a, b

seed = int(sys.argv[1])
limit = 10**9

# Build worst-case input: consecutive Fibonacci numbers near the limit
# Using seed to deterministically pick which pair to use (though construction is fixed)
a, b = fib_up_to(limit)
# Ensure A > B and both <= 10^9, with A = F_{k+1}, B = F_k
if b <= limit:
    A, B = b, a
else:
    A, B = a, b - a  # previous pair

# Deterministic selection based on seed (though worst case is unique for this construction)
# Use seed only to satisfy requirement of reading it, but construction is fixed
if seed % 2 == 1:
    A, B = B, A  # swap only if seed is odd, but worst case remains same

data = f"{A}\n{B}\n"
assert len(data.encode()) <= 100  # generous bound for 2 numbers up to 1e9
print(data, end='')
```