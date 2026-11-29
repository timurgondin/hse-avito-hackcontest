n, w, l = map(int, input().split())
v = []
for i in range(n):
    x1, y1, z1, x2, y2, z2 = map(int, input().split())
    v.append((z1, 1, (x2 - x1) * (y2 - y1), i))
    v.append((z2, 0, (x2 - x1) * (y2 - y1), i))
v.sort()
k = 0
mx = 10**10
ans = 0
for i in range(len(v)):
    if v[i][1] == 0:
        ans -= v[i][2]
        k -= 1
    else:
        ans += v[i][2]
        k += 1
    if ans == w * l:
        mx = min(mx, k)
if mx == 10**10:
    print("NO")
    exit(0)
print("YES")
ans = 0
d = [0] * (n + 10)
k = 0
for i in range(n):
    if v[i][1] == 0:
        ans -= v[i][2]
        k -= 1
        d[v[i][3]] = 0
    else:
        ans += v[i][2]
        k += 1
        d[v[i][3]] = 1
    if ans == w * l and k == mx:
        break
b = []
for i in range(n):
    if d[i] == 1:
        b.append(i + 1)
print(len(b))
for i in range(len(b)):
    print(b[i], end = " ")