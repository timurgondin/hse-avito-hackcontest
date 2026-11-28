import random, sys

random.seed(int(sys.argv[1]))

n = 1000
k = 10

# Генерируем имена файлов длиной до 2000 символов — используем короткие, но разные
files = []
for i in range(n):
    # Генерируем случайную строку длины от 1 до 2000
    length = random.randint(1, 2000)
    s = ''.join(random.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(length))
    files.append(s)

# Генерируем запросы — все разные, чтобы вызвать максимальное число Dijkstra
query = list(range(1, k+1))

print(n)
for f in files:
    print(f)
print(k)
print(*query)
