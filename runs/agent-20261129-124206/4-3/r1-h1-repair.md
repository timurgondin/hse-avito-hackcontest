```python
import sys

seed = int(sys.argv[1])
n = 2
W = 10
L = 10

# Two non-overlapping blocks: first [0,2], second [1,3] in z
# Both cover full W x L area
blocks = [
    (0, 0, 0, 10, 10, 2),
    (0, 0, 1, 10, 10, 3)
]

data = f"{n} {W} {L}\n"
for i, (x1, y1, z1, x2, y2, z2) in enumerate(blocks):
    data += f"{x1} {y1} {z1} {x2} {y2} {z2}\n"

assert len(data.encode()) <= 1024
print(data, end='')
```