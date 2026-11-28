import random, sys

random.seed(int(sys.argv[1]))

n = 1
k = 1
files = ["a"]
query = [1]

print(n)
for f in files:
    print(f)
print(k)
print(*query)
