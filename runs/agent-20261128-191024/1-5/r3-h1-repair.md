```python
import sys

seed = int(sys.argv[1])
# Construction from hypothesis: K2=1, P2=1, N2=1, M=1, K1=10^6+1
# But validator requires all numbers <= 10^6, so we use maximum allowed K1 = 10^6
# To trigger the bug, we need F=1 (i.e., M=1) and K2=1, P2=1, N2=1
# and K1 as large as possible (10^6) to show the issue with incomplete search up to 10^6
K1 = 10**6
M = 1
K2 = 1
P2 = 1
N2 = 1

data = f"{K1} {M} {K2} {P2} {N2}"
assert len(data.encode()) <= 100  # well under any reasonable limit
print(data)
```