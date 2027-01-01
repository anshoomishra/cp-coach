import random
import sys

seed, size = map(int, sys.argv[1:])
random.seed(seed)
n = random.randint(1, size)
print(n)
print(*[random.randint(-5, 5) for _ in range(n)])
