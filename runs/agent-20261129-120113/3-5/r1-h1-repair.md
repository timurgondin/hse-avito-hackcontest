```python
import sys

seed = int(sys.argv[1])
n = 1
root = 1
key = 10
color = 'R'

data = f"{n} {root}\n{root} {key} null null {color}\n"
print(data, end='')
```