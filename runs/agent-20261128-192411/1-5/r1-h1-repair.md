```python
import sys
import math

seed = int(sys.argv[1])
# Construction: worst-case for TLE hypothesis (but actually OK in practice)
# We need F = (P2-1)*M + N2 > 1, and F-1 with many small divisors
# But since TLE hypothesis was not confirmed, we just generate a valid test

# Use seed to deterministically generate parameters
a = (seed * 7 + 1) % 100000 + 1
b = (seed * 11 + 2) % 100000 + 1
c = (seed * 13 + 3) % 100000 + 1
d = (seed * 17 + 4) % 100000 + 1
e = (seed * 19 + 5) % 100000 + 1

# Ensure constraints: K1, M, K2, P2, N2 <= 10^6
K1 = a
M = b
K2 = c
P2 = d
N2 = e

# Validate constraints
assert 1 <= K1 <= 10**6
assert 1 <= M <= 10**6
assert 1 <= K2 <= 10**6
assert 1 <= P2 <= 10**6
assert 1 <= N2 <= M

# Build input string
data = f"{K1} {M} {K2} {P2} {N2}"
assert len(data.encode()) <= 28  # As per telemetry, max size is 28 bytes

print(data)
```