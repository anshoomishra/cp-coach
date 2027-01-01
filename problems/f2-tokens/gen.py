import random
import sys

seed, size = map(int, sys.argv[1:])
random.seed(seed)
w = random.randint(0, size)
print(w, random.randint(0 if w else 1, size))
