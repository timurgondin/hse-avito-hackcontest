n, w, l = map(int, input().split())
blocks = []
best_size = 10 ** 6
best_ind = []
ans = 0

for i in range(n):
    x1, y1, z1, x2, y2, z2 = map(int, input().split())
    blocks.append((x1, y1, z1, x2, y2, z2, i + 1))

events = []
for block in blocks:
    x1, y1, z1, x2, y2, z2, index = block
    events.append((z1, 1, block))
    events.append((z2, -1, block))
events.sort()


active_intervals = [[0] * l for i in range(w)]
current_sum = 0
pik_block = []

def update_coverage(x1, y1, x2, y2, true = 1):
    global current_sum
    for x in range(x1, x2):
        for y in range(y1, y2):
            if true == 1 and active_intervals[x][y] == 0:
                active_intervals[x][y] = 1
                current_sum += 1
            elif true == 0 and active_intervals[x][y] == 1:
                active_intervals[x][y] = 0
                current_sum -= 1


for z, event, block in events:
    x1, y1, z1, x2, y2, z2, index = block
    if event == 1:
        pik_block.append(index)
        update_coverage(x1, y1, x2, y2, true = 1)
    else:
        pik_block.remove(index)
        update_coverage(x1, y1, x2, y2, true = 0)

    if current_sum == w * l:
        if best_size > len(pik_block):
            best_size = len(pik_block)
            best_ind = pik_block[:]
            ans = 1

if ans == 1:
    print('YES')
    print(best_size)
    best_ind.sort()
    print(*best_ind, sep='\n')
else:
    print('NO')