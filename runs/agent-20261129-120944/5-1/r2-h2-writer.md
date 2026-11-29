import sys
seed = int(sys.argv[1])
n = 200000
c = (seed % (2**18 - 1)) + 1
a = [c] * n
data = f"1\n{n}\n{' '.join(map(str, a))}\n"
assert len(data.encode()) <= 2 * 1024 * 1024
print(data, end='')