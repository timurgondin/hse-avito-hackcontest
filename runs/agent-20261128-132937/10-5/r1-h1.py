import random, sys
random.seed(int(sys.argv[1]))

n = 1
x0 = random.randint(-10000, 10000)
y0 = random.randint(-10000, 10000)
x1 = x0
y1 = y0

print(n, x0, y0)
print(x1, y1)
