import random, sys
random.seed(int(sys.argv[1]))

M = random.randint(1, 100)
N2 = random.randint(M + 1, M + 10)  # N2 > M — противоречие
P2 = random.randint(1, 5)
K2 = random.randint(1, P2 * M + 100)  # может быть любой — но этажа N2 нет

# K1 — любое, но валидное
K1 = random.randint(1, 1000)

# Проверка ограничений
assert 1 <= K1 <= 10**6
assert 1 <= M <= 10**6
assert 1 <= K2 <= 10**6
assert 1 <= P2 <= 10**6
assert 1 <= N2 <= 10**6

print(K1, M, K2, P2, N2)
