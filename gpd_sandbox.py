import geopandas as gpd
import matplotlib.pyplot as plt
from shapely.geometry import Point

world = gpd.read_file("custom.geo.json")
country = world[world["name"] == "Russia"]


fig, ax = plt.subplots()

world.plot(ax=ax)
# Save the extent before country.plot, which may autoscale the axes.
xlim = ax.get_xlim()
ylim = ax.get_ylim()


ax.set_adjustable("box")

highlight = None


def on_mouse_move(event):
	global highlight

	if event.inaxes != ax or event.xdata is None or event.ydata is None:
		return

	if highlight is not None:
		highlight.remove()
		highlight = None

	point = Point(event.xdata, event.ydata)
	#hovered = world[world.geometry.apply(lambda geometry: geometry.covers(point))]
	hovered = world[world.geometry.contains(point)]
	if not hovered.empty:
		highlight = hovered.plot(
			ax=ax,
			facecolor="yellow",
			edgecolor="black",
			linewidth=1.5,
			alpha=0.7,
			zorder=3,
		).collections[-1]
		ax.set_aspect("equal", adjustable="box")
	fig.canvas.draw_idle()


fig.canvas.mpl_connect("motion_notify_event", on_mouse_move)


plt.show()