import rrsr
import pandas as pd
import matplotlib.pyplot as plt
import geopandas as gpd
from shapely.geometry import Point
from PIL import Image
deck = rrsr.Deck("data")
world = gpd.read_file("custom.geo.json")

highlight = None
df = pd.read_csv("stats.csv", index_col=0)
def on_mouse_move(event):
	global highlight,hovered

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

def enable_map_navigation(fig, ax, on_click=None):
	drag_start = None
	start_xlim = None
	start_ylim = None
	is_dragging = False

	def on_press(event):
		nonlocal drag_start, start_xlim, start_ylim, is_dragging
		if event.inaxes != ax or event.button != 1:
			return
		drag_start = (event.x, event.y)
		start_xlim = ax.get_xlim()
		start_ylim = ax.get_ylim()
		is_dragging = False

	def on_motion(event):
		nonlocal is_dragging
		if drag_start is None or start_xlim is None or start_ylim is None:
			on_mouse_move(event)
			return
		if event.x is None or event.y is None:
			return

		dx = event.x - drag_start[0]
		dy = event.y - drag_start[1]
		if not is_dragging and abs(dx) < 3 and abs(dy) < 3:
			return

		is_dragging = True
		x_shift = dx * (start_xlim[1] - start_xlim[0]) / ax.bbox.width
		y_shift = dy * (start_ylim[1] - start_ylim[0]) / ax.bbox.height
		ax.set_xlim(start_xlim[0] - x_shift, start_xlim[1] - x_shift)
		ax.set_ylim(start_ylim[0] - y_shift, start_ylim[1] - y_shift)
		fig.canvas.draw_idle()

	def on_release(event):
		nonlocal drag_start, start_xlim, start_ylim, is_dragging
		if drag_start is None or event.button != 1:
			return
		if (
			not is_dragging
			and on_click is not None
			and event.inaxes == ax
			and event.xdata is not None
			and event.ydata is not None
		):
			on_click(event)
		drag_start = None
		start_xlim = None
		start_ylim = None
		is_dragging = False

	def on_scroll(event):
		if event.inaxes != ax or event.xdata is None or event.ydata is None:
			return
		scale = 1.2 ** (-event.step)
		xmin, xmax = ax.get_xlim()
		ymin, ymax = ax.get_ylim()
		ax.set_xlim(
			event.xdata + (xmin - event.xdata) * scale,
			event.xdata + (xmax - event.xdata) * scale,
		)
		ax.set_ylim(
			event.ydata + (ymin - event.ydata) * scale,
			event.ydata + (ymax - event.ydata) * scale,
		)
		fig.canvas.draw_idle()

	fig.canvas.mpl_connect("button_press_event", on_press)
	fig.canvas.mpl_connect("motion_notify_event", on_motion)
	fig.canvas.mpl_connect("button_release_event", on_release)
	fig.canvas.mpl_connect("scroll_event", on_scroll)

def show_figure(fig, close_is_expected=None):
	closed_by_user = False

	def on_close(_event):
		nonlocal closed_by_user
		if _event.canvas is fig.canvas and (
			close_is_expected is None or not close_is_expected()
		):
			closed_by_user = True

	fig.canvas.mpl_connect("close_event", on_close)
	plt.show()
	if closed_by_user:
		raise KeyboardInterrupt("Matplotlib window closed by user")

def zoom_to_country(ax, country):
	geometries = [
		geometry
		for geometry in country.geometry
		if geometry is not None and not geometry.is_empty
	]
	if not geometries:
		raise ValueError("Cannot zoom to an empty country geometry.")

	geometry = max(geometries, key=lambda item: item.area)
	if geometry.geom_type == "MultiPolygon":
		geometry = max(geometry.geoms, key=lambda item: item.area)

	min_x, min_y, max_x, max_y = geometry.bounds
	padding = max(max_x - min_x, max_y - min_y) * 0.1
	ax.set_xlim(min_x - padding, max_x + padding)
	ax.set_ylim(min_y - padding, max_y + padding)

def confirm_rating(rating):
    out = input(f"Confirme tu {rating}? ({rrsr.RATING_AGAIN}:again, {rrsr.RATING_HARD}:hard, {rrsr.RATING_GOOD}:good, {rrsr.RATING_EASY}:easy)")
    if out:
         return int(out)
    else:
         return rating

with deck:
    while True:
        card = deck.pick()
        if isinstance(card, rrsr.Wait):
            input(f"Wait for {card.duration} until {card.until}")
        elif card is rrsr.FINISHED:
            print("Finished!")
            break
        else:
            assert isinstance(card, pd.Series)
            card_name:str = card.name # type: ignore
            pays,mode = card_name.split("_")
            ratings = deck.rate(card)
            if mode=="P1": # place sur la carte -> nom
                print("Quel est le nom de ce pays ?")

                fig, ax = plt.subplots()

                world.plot(ax=ax)
                country = world[world["name_fr"] == pays]

                country.plot(ax=ax, color="red", alpha=0.5)
                ax.set_aspect("equal", adjustable="box")
                zoom_to_country(ax, country)
                enable_map_navigation(fig, ax)
                plt.show()

                
                answer = input("Réponse : ")

                if answer==pays:
                    print("Correct!")
                    ratings(confirm_rating(rrsr.RATING_GOOD))
                    
                else:
                    print(f"Incorrect! La bonne réponse est {pays}.")
                    ratings(confirm_rating(rrsr.RATING_AGAIN))
                    
                    user_country = world[world["name_fr"] == answer]


            elif mode=="P2": # nom -> place sur la carte
                print(f"Où se trouve {pays} ?")
                country = world[world["name_fr"] == pays]


                fig, ax = plt.subplots()

                world.plot(ax=ax)
                country = world[world["name_fr"] == pays]
                ax.set_aspect("equal", adjustable="box")
                hovered = pd.DataFrame()

                def select_country(event):
                    global hovered
                    point = Point(event.xdata, event.ydata)
                    hovered = world[world.geometry.contains(point)]
                    if not hovered.empty:
                        plt.close(fig)

                enable_map_navigation(fig, ax, select_country)
                plt.show()
                plt.close(fig)
                if hovered["name_fr"].iloc[0] == pays:
                    print("Correct!")
                    ratings(confirm_rating(rrsr.RATING_GOOD))
                else:
                    print(f"Incorrect! Tu as sélectionné {hovered['name_fr'].values[0]}")
                    
                    fig, ax = plt.subplots()
                    world.plot(ax=ax)
                    country.plot(ax=ax, color="red", alpha=0.5)
                    ax.set_aspect("equal", adjustable="box")
                    zoom_to_country(ax, country)
                    enable_map_navigation(fig, ax)
                    plt.show()
                    ratings(confirm_rating(rrsr.RATING_GOOD))
                plt.close(fig)

                answer = input("Réponse : ")
            elif mode=="D1": # drapeau -> nom
                print("Nom de ce pays?")
                file = f"drapeaux2/{df.at[pays,"Drapeau"]}"
                image = Image.open(file)
                fig, ax = plt.subplots()
                ax.imshow(image)
                ax.axis("off")
                plt.show()
                answer = input()
                if answer == pays:
                     print("Correct")
                     ratings(confirm_rating(rrsr.RATING_GOOD))
                else:
                     print(f"Incorrect: {pays}")
                     ratings(confirm_rating(rrsr.RATING_AGAIN))
            elif mode=="D2": # nom -> drapeau
                input("Drapeau de {pays}?")
                image = Image.open(file)
                fig, ax = plt.subplots()
                ax.imshow(image)
                ax.axis("off")
                show_figure(fig)
                r = input(f"Rating? ({rrsr.RATING_AGAIN}:again, {rrsr.RATING_HARD}:hard, {rrsr.RATING_GOOD}:good, {rrsr.RATING_EASY}:easy)")
                ratings(r)

            elif mode=="C1": # capitale -> nom
                capitale = df.at[pays,"Capitale"]
                answer = input("Pays avec comme capitale {capitale}?")
                if answer == pays:
                     print("Correct")
                     ratings(confirm_rating(rrsr.RATING_GOOD))
                else:
                     print(f"Incorrect: {pays}")
                     ratings(confirm_rating(rrsr.RATING_AGAIN))

            elif mode=="C2": # nom -> capitale
                capitale = df.at[pays,"Capitale"]
                answer = input("Capitale de {pays}?")
                if answer == capitale:
                     print("Correct")
                     ratings(confirm_rating(rrsr.RATING_GOOD))
                else:
                     print(f"Incorrect: {capitale}")
                     ratings(confirm_rating(rrsr.RATING_AGAIN))
        pass