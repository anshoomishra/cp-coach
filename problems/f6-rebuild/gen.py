import random
import sys

seed, size = map(int, sys.argv[1:])
random.seed(seed)
n = random.randint(1, size)
values = random.sample(range(-20, 21), n)
pre, ino = [], []


def build(vals):
    if not vals:
        return
    cut = random.randrange(len(vals))
    pre.append(vals[cut])
    build(vals[:cut])
    ino.append(vals[cut])
    build(vals[cut + 1:])


build(values)
print(n)
print(*pre)
print(*ino)
