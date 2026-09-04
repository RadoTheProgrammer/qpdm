import matplotlib.pyplot as plt
import numpy as np

keys = np.linspace(0.01, 1, 100)
a = -np.log(keys)

plt.plot(keys, a)

plt.show()