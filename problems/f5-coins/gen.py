import random
import sys

seed, size = map(int, sys.argv[1:])
random.seed(seed)
n = random.randint(1, min(size, 4))
print(n, random.randint(0, 2 * size))
print(*random.sample(range(1, size + 4), n))
