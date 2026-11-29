```python
import sys

seed = int(sys.argv[1])
# Generate Fibonacci numbers up to 10^9
fib = [1, 1]
while fib[-1] <= 10**9:
    fib.append(fib[-1] + fib[-2])
# Find the largest pair of consecutive Fibonacci numbers <= 10^9
k = len(fib) - 2
a, b = fib[k+1], fib[k]
# Ensure a, b are within constraints and a >= b
if a > 10**9:
    k -= 1
    a, b = fib[k+1], fib[k]
# Use seed to select a valid pair if needed (though only one pair exists near limit)
# For determinism, use seed to pick from top few pairs
idx = min(len(fib)-2, max(2, (seed % 5) + len(fib) - 7))
a, b = fib[idx+1], fib[idx]
data = f"{a}\n{b}\n"
assert len(data.encode()) <= 1000
print(data, end='')
```