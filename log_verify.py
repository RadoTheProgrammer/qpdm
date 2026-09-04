import numpy as np


weights = [3, 1, 1, 1]
n = 100000
count = 0
for _ in range(n):
    u = np.random.random(4)
    keys = -np.log(u) / np.array(weights)

    index = np.argsort(keys)
    if index[0] == 0:
        count += 1

print(count / n)