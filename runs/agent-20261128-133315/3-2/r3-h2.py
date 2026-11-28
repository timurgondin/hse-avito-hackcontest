import random, sys

random.seed(int(sys.argv[1]))

n = random.randint(2, 1000)
k = random.randint(1, 10)

# Генерируем имена файлов в случайном порядке (не лексикографически!)
# Чтобы нарушить логику неправильного решения, которое полагается на сортировку
files = []
for _ in range(n):
    length = random.randint(1, 2000)
    s = ''.join(random.choice('abcdefghijklmnopqrstuvwxyz') for _ in range(length))
    files.append(s)

# Генерируем запросы
query = [1] + [random.randint(1, n) for _ in range(k)]

print(n)
for f in files:
    print(f)
print(k)
print(" ".join(map(str, query)))
