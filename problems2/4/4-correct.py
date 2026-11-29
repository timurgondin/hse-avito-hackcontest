import gc


n, w, l = map(int, input().split())
arr = []
val = 0
mn = 10 ** 9
tmp = 0
d = dict()
for i in range(n):
    x1, y1, z1, x2, y2, z2 = map(int, input().split())
    d[i] = abs(x1 - x2) * abs(y1 - y2)
    a, b = min(z1, z2), max(z1, z2)
    arr.append((a, 1, i))
    arr.append((b, -1, i))
arr.sort()

for i in range(len(arr)):
    if arr[i][1] == 1:
        val += 1
        tmp += d[arr[i][2]]
    elif arr[i][1] == -1:
        val -= 1
        tmp -= d[arr[i][2]]
    if (val < mn) and (tmp == w * l):
        mn = val

if mn >= 10 ** 9:
    print('NO')
else:
    val = 0
    ans = set()
    tmp = 0
    for i in range(len(arr)):
        if arr[i][1] == 1:
            val += 1
            ans.add(arr[i][2] + 1)
            tmp += d[arr[i][2]]
        elif arr[i][1] == -1:
            val -= 1
            ans.remove(arr[i][2] + 1)
            tmp -= d[arr[i][2]]
        if val == mn and (tmp == w * l):
            gc.collect()
            break
    print('YES')
    print(mn)
    print(*ans)