import geopandas as gpd
import matplotlib.pyplot as plt
world = gpd.read_file("custom.geo.json")
country = world[world["name"] == "France"]


fig, ax = plt.subplots()

world.plot(ax=ax)
country.plot(ax=ax, color="red", alpha=0.5)

world.to_
plt.show()