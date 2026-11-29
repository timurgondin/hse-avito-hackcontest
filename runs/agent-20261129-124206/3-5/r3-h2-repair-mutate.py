import random, re, subprocess, sys

BASE = '/Users/gondin/projects/hse-avito-hackcontest/runs/agent-20261129-124206/3-5/r3-h2-repair.py'
PER_BASE = 10
NUM = re.compile(rb"-?\d+")


def mutate(data, rnd):
    toks = list(NUM.finditer(data))
    if not toks:
        return data
    vals = [m.group() for m in toks]
    new = list(vals)
    for _ in range(rnd.randint(1, 3)):
        i = rnd.randrange(len(vals))
        if i == 0 and len(vals) > 1 and rnd.random() < 0.8:  # первое число часто N: его правка ломает формат
            continue
        op, v = rnd.random(), int(new[i])
        if op < 0.35:
            new[i] = vals[rnd.randrange(len(vals))]
        elif op < 0.6:
            new[i] = str(v + rnd.choice((-1, 1))).encode()
        elif op < 0.8:
            new[i] = str(rnd.choice((0, 1, 2)) * (1 if v >= 0 else -1)).encode()
        else:
            j = rnd.randrange(len(vals))
            new[i], new[j] = new[j], new[i]
    out, last = [], 0
    for m, v in zip(toks, new):
        out += [data[last:m.start()], v]
        last = m.end()
    out.append(data[last:])
    return b"".join(out)


seed = int(sys.argv[1])
base = subprocess.run([sys.executable, BASE, str((seed - 1) // PER_BASE + 1)],
                      capture_output=True, timeout=4).stdout
sys.stdout.buffer.write(mutate(base, random.Random(seed)))