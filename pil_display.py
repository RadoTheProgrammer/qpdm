from PIL import Image
import matplotlib.pyplot as plt

image = Image.open("drapeaux/Iran.svg")
image.show
fig, ax = plt.subplots()
print(type(fig),type(ax))
ax.imshow(image)
ax.axis("off")
plt.show()
plt.close(fig)