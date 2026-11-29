import bisect


events: list[tuple[int, int, int, int]] = []  # (z, start(1)/end(0), S, blc_id)

N, W, L = map(int, input().split())

for i in range(N):
    x1, y1, z1, x2, y2, z2 = map(int, input().split())
    bisect.insort(events, (z1, 1, (x2 - x1) * (y2 - y1), i + 1))
    bisect.insort(events, (z2, 0, (x2 - x1) * (y2 - y1), i + 1))

S = 0
blc_cnt: int = 0
blcs: set[int] = set()
min_blc_cnt: int = N + 1
min_blcs: set[int] = set()

for event in events:
    if not event[1]:
        blc_cnt -= 1
        blcs.discard(event[3])
        S -= event[2]
    else:
        blc_cnt += 1
        blcs.add(event[3])
        S += event[2]
        if S == W * L and min_blc_cnt > blc_cnt:
            min_blc_cnt = blc_cnt
            min_blcs = blcs.copy()

if min_blc_cnt == N + 1:
    print("NO")
else:
    print("YES")
    print(min_blc_cnt)
    for i in min_blcs:
        print(i)