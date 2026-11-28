### Генератор 1
```python
import random
import sys
import time

random.seed(int(sys.argv[1]))

def is_fibonacci(x):
    if x < 1:
        return False
    a, b = 1, 1
    while b < x:
        a, b = b, a + b
    return b == x

def correct_solution(nums):
    return ['Yes' if is_fibonacci(x) else 'No' for x in nums]

def wrong_solution(nums):
    mod = 100000
    a = [[] for _ in range(mod)]
    f1, f2 = 1, 1
    a[1].append(1)
    while f2 < 10 ** 5001:
        f1, f2 = f2, f1 + f2
        a[f2 % mod].append(f2)
    results = []
    for x in nums:
        if x in a[x % mod]:
            results.append("Yes")
        else:
            results.append("No")
    return results

t0 = time.time()
best = None
while time.time() - t0 < 1.5:
    # Генерируем небольшой тест: N от 1 до 5, числа от 1 до 10^5 (чтобы проверить коллизии по модулю)
    N = random.randint(1, 5)
    nums = []
    for _ in range(N):
        # Генерируем случайное число, но стараемся попасть в диапазон, где коллизии возможны
        # (маленькие числа, особенно в районе 10^5, где mod=100000)
        x = random.randint(1, 200000)
        nums.append(x)
    
    try:
        correct_ans = correct_solution(nums)
        wrong_ans = wrong_solution(nums)
        if correct_ans != wrong_ans:
            best = (N, nums)
            break
    except:
        continue

if best is None:
    # Если не нашли, используем фиксированный тест как fallback
    best = (1, [100001])

N, nums = best
print(N)
for x in nums:
    print(x)
```