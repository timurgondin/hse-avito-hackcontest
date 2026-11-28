import random, sys

random.seed(int(sys.argv[1]))

n = 1
k = random.randint(1, 10)

# Единственное имя — любое (по условию длина ≤2000, строчные латинские)
length = random.randint(1, 2000)
files = [''.join(random.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(length))]

# Единственный файл — всегда 1
a = [1] * k  # все запросы — на тот же файл

print(n)
for f in files:
    print(f)
print(k)
print(' '.join(map(str, a)))
