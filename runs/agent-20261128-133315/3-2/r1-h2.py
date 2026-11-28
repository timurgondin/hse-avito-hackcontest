import random, sys

random.seed(int(sys.argv[1]))

# Максимальные размеры по условию: n=1000, k=10, длина имени ≤2000
n = 1000
k = 10

# Генерируем имена: все одинаковые — это худший случай для неправильного решения,
# т.к. оно делает O(n^2) операций при вычислении LCP и добавлении рёбер Alt
# (в `slice_max` и `common` при одинаковых строках `common` — O(len), а len=2000, и всего O(n^2 * len) = 4e9)
files = []
for i in range(n):
    # Длина имени = 2000 (максимум)
    files.append('a' * 2000)

# Последовательность запросов — случайная, но все разные, чтобы вызвать много Dijkstra
a = list(range(1, k+1))  # 1..10

print(n)
for f in files:
    print(f)
print(k)
print(' '.join(map(str, a)))
