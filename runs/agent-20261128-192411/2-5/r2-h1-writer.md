import sys
import random

seed = int(sys.argv[1])
random.seed(seed)

A = random.randint(2, 10**9)
B = 1

data = f"{A}\n{B}\n"
print(data, end='')