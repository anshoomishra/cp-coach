import random
import sys

seed, size = map(int, sys.argv[1:])
random.seed(seed)
print(random.randint(0, size), random.randint(0, size * size + 5))
