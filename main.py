import rrsr
print(rrsr.__file__)
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle
import geopandas as gpd
import random
from shapely.geometry import Point
from PIL import Image
from platformdirs import user_data_path
import os
import shutil
import sys
from pathlib import Path

plt.rcParams.update({
    "figure.facecolor": "black",
    "axes.facecolor": "black",
    "text.color": "white",
    "axes.labelcolor": "white",
    "axes.titlecolor": "white",
    "xtick.color": "white",
    "ytick.color": "white",
})

print("HELLO WORLD")
ASSET_DIR = Path(getattr(sys, "_MEIPASS", Path(__file__).resolve().parent)) / "assets"
SHOW_RATINGS_DETAIL = False

DATA_DIR = user_data_path(
    "qpdm",
    "RadoTheProgrammer",
    ensure_exists=True
)

print(DATA_DIR)
DECK_DIR = DATA_DIR/"deck"
print(DECK_DIR)
N_CHOIX_DRAPEAUX = 16

QUIT_ANSWER = "quit"
if not os.path.exists(DECK_DIR):
    shutil.copytree(ASSET_DIR / "deck", DECK_DIR)

deck = rrsr.Deck(DECK_DIR)
world = gpd.read_file(ASSET_DIR / "custom.geo.json")

highlight = None
df = pd.read_csv(ASSET_DIR / "data.csv", index_col=0)

MICROSTATES = {"Andorre", "Monaco","Vatican"}


def plot_world(ax):
	world.plot(ax=ax)
	microstates = world[world["name_fr"].isin(MICROSTATES)]
	microstates.boundary.plot(
		ax=ax,
		color="#ff6b35",
		linewidth=2.5,
		zorder=4,
	)


def country_at_point(point):
	candidates = world[world.geometry.covers(point)]
	if candidates.empty:
		return candidates

	index = min(
		candidates.index,
		key=lambda item: (
			world.at[item, "name_fr"] not in MICROSTATES,
			world.at[item, "geometry"].area,
		),
	)
	return world.loc[[index]]


def order_cards(deck:rrsr.Deck):
    
    with open(ASSET_DIR / "cards_order.txt", "r", errors="replace") as f:
        order_names = [
            line.strip()
            for line in f
        ]
        
    order = list(deck.cards.index)
    positions = list(range(len(order)))

    for pos, label in zip(positions, order_names):
        order[pos] = label
    print(deck.cards.loc[order[0]])
    deck.cards = deck.cards.loc[order]

    print(deck.new)
def on_mouse_move(event):
	global highlight,hovered

	if event.inaxes != ax or event.xdata is None or event.ydata is None:
		return

	if highlight is not None:
		highlight.remove()
		highlight = None

	point = Point(event.xdata, event.ydata)
	#hovered = world[world.geometry.apply(lambda geometry: geometry.covers(point))]
	hovered = country_at_point(point)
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

def confirm_rating(rating,ratings):
    print(ratings)
    out = input_with_quit(f"Confirme tu {rating}? ({rrsr.RATING_AGAIN}:again, {rrsr.RATING_HARD}:hard, {rrsr.RATING_GOOD}:good, {rrsr.RATING_EASY}:easy)\n")
    if out:
         return int(out)
    else:
         return rating

def random_flag_choices(correct_country):
    available = [
        name for name in df.index
        if name != correct_country and pd.notna(df.at[name, "Drapeau"])
    ]
    count = min(max(N_CHOIX_DRAPEAUX - 1, 0), len(available))
    choices = [correct_country] + random.sample(available, count)
    random.shuffle(choices)
    return choices

def input_with_quit(prompt):
    answer = input(prompt)
    if answer.lower() == QUIT_ANSWER:
        print("Exiting...")
        sys.exit(0)
    return answer

def flag_image_path(country: str) -> Path:
    filename = df.at[country, "Drapeau"]
    if pd.isna(filename):
        raise ValueError(f"No flag image configured for {country}")
    return ASSET_DIR / "drapeaux" / str(filename)

order_cards(deck)

while True:
    card,status = deck.pick()


    print("\n"*20)
    print(deck.status_overview())
    print(status)
    if isinstance(card, rrsr.Wait):
        input_with_quit(f"Wait for {card.duration} until {card.until}")
    elif card is rrsr.FINISHED:
        print("Finished!")
        break
    else:
        assert isinstance(card, pd.Series)
        card_name:str = card.name # type: ignore
        #card_name = "Andorre_P2" # DEBUG
        pays,mode = card_name.split("_")
        ratings = deck.rate(card)
        mode = "P2"
        #mode = "P1"
        if mode=="P1": # place sur la carte -> nom
            print("Quel est le nom de ce pays ?")

            fig, ax = plt.subplots()

            plot_world(ax)
            country = world[world["name_fr"] == pays]

            country.plot(ax=ax, color="red", alpha=0.5)
            ax.set_aspect("equal", adjustable="box")
            zoom_to_country(ax, country)
            enable_map_navigation(fig, ax)
            plt.show()

            
            answer = input_with_quit("Réponse : ")

            if answer==pays:
                print("Correct!")
                ratings(confirm_rating(rrsr.RATING_GOOD,ratings))
            else:
                print(f"Incorrect! La bonne réponse est {pays}.")
                ratings(confirm_rating(rrsr.RATING_AGAIN,ratings))
                
                user_country = world[world["name_fr"] == answer]


        elif mode=="P2": # nom -> place sur la carte
            print(f"Où se trouve {pays} ?")
            country = world[world["name_fr"] == pays]


            fig, ax = plt.subplots()

            plot_world(ax)
            country = world[world["name_fr"] == pays]
            pass
            ax.set_aspect("equal", adjustable="box")
            hovered = pd.DataFrame()

            def select_country(event):
                global hovered
                point = Point(event.xdata, event.ydata)
                hovered = country_at_point(point)
                if not hovered.empty:
                    plt.close(fig)

            enable_map_navigation(fig, ax, select_country)
            plt.show() #proper way to quit

            plt.close(fig)
            if hovered["name_fr"].iloc[0] == pays:
                print("Correct!")
                ratings(confirm_rating(rrsr.RATING_GOOD,ratings))
            else:
                print(f"Incorrect! Tu as sélectionné {hovered['name_fr'].values[0]}")
                
                fig, ax = plt.subplots()
                plot_world(ax)
                country.plot(ax=ax, color="red", alpha=0.5, aspect=None)
                ax.set_aspect("equal", adjustable="box")
                zoom_to_country(ax, country)
                country_name = fig.text(0.5, 0.98, "", ha="center", color="white")

                def show_country_name(event):
                    if (
                        event.inaxes != ax
                        or event.xdata is None
                        or event.ydata is None
                    ):
                        country_name.set_text("")
                    else:
                        hovered_country = country_at_point(
                            Point(event.xdata, event.ydata)
                        )
                        name = (
                            hovered_country["name_fr"].iloc[0]
                            if not hovered_country.empty
                            else ""
                        )
                        country_name.set_text(name)
                    fig.canvas.draw_idle()

                fig.canvas.mpl_connect("motion_notify_event", show_country_name)
                enable_map_navigation(fig, ax)
                plt.show()
                ratings(confirm_rating(rrsr.RATING_AGAIN,ratings))
            plt.close(fig)

            #answer = input_with_quit("Réponse : ")
        elif mode=="D1": # drapeau -> nom
            print("Nom de ce pays?")
            file = flag_image_path(pays)
            image = Image.open(file)
            fig, ax = plt.subplots()
            ax.imshow(image)
            ax.axis("off")
            plt.show()
            answer = input_with_quit("")
            if answer == pays:
                    print("Correct")
                    ratings(confirm_rating(rrsr.RATING_GOOD,ratings))
            else:
                    print(f"Incorrect: {pays}")
                    ratings(confirm_rating(rrsr.RATING_AGAIN,ratings))
        elif mode=="D2": # nom -> drapeau
            if N_CHOIX_DRAPEAUX:
                print(f"Choisis le drapeau de {pays} :")
                
                choices = random_flag_choices(pays)
                columns = min(5, len(choices))
                rows = (len(choices) + columns - 1) // columns
                fig, axes = plt.subplots(
                    rows, columns,
                    figsize=(2.2 * columns, 2 * rows),
                    squeeze=False,
                )
                choice_axes = list(axes.flat[:len(choices)])
                for unused_ax in axes.flat[len(choices):]:
                    unused_ax.axis("off")

                for i, (country, choice_ax) in enumerate(zip(choices, choice_axes), 1):
                    file = flag_image_path(country)
                    choice_ax.imshow(Image.open(file))
                    choice_ax.set_title(str(i))
                    choice_ax.axis("off")

                flag_name = fig.text(0.5, 0.98, "", ha="center", color="white")
                selected = {"country": ""}
                answered = {"incorrect": False}

                def show_flag_name(event):
                    if not answered["incorrect"]:
                        return
                    if event.inaxes in choice_axes:
                        flag_name.set_text(choices[choice_axes.index(event.inaxes)])
                    else:
                        flag_name.set_text("")
                    fig.canvas.draw_idle()

                def select_flag(event):
                    global rating
                    if answered["incorrect"]:
                        plt.close(fig)
                        return
                    if event.inaxes in choice_axes:
                        index = choice_axes.index(event.inaxes)
                        selected["country"] = choices[index]
                    if selected["country"] == pays:
                        print("Correct")
                        rating = rrsr.RATING_GOOD
                        plt.close(fig)
                    else:
                        print(f"Incorrect: {pays}")
                        rating = rrsr.RATING_AGAIN
                        correct_ax = choice_axes[choices.index(pays)]
                        correct_ax.set_title(f"{choices.index(pays) + 1} ✓ Correct")
                        correct_ax.add_patch(Rectangle(
                            (0, 0), 1, 1,
                            transform=correct_ax.transAxes,
                            fill=False,
                            edgecolor="lime",
                            linewidth=5,
                            zorder=10,
                            clip_on=False,
                        ))
                        answered["incorrect"] = True
                        fig.canvas.draw_idle()
                        print("Le drapeau correct est encadré en vert. Clique pour continuer.")

                fig.canvas.mpl_connect("button_press_event", select_flag)
                fig.canvas.mpl_connect("motion_notify_event", show_flag_name)
                plt.show()
                ratings(confirm_rating(rating,ratings))

            else:
                input_with_quit(f"Drapeau de {pays}?")
                file = flag_image_path(pays)
                image = Image.open(file)
                fig, ax = plt.subplots()
                ax.imshow(image)
                ax.axis("off")
                plt.show()
                r = input_with_quit(f"Rating? ({rrsr.RATING_AGAIN}:again, {rrsr.RATING_HARD}:hard, {rrsr.RATING_GOOD}:good, {rrsr.RATING_EASY}:easy)\n{ratings}")
                ratings(int(r))

        elif mode=="C1": # capitale -> nom
            capitale = df.at[pays,"Capitale"]
            answer = input_with_quit(f"Pays avec comme capitale {capitale}?")
            if answer == pays:
                    print("Correct")
                    ratings(confirm_rating(rrsr.RATING_GOOD,ratings))
            else:
                    print(f"Incorrect: {pays}")
                    ratings(confirm_rating(rrsr.RATING_AGAIN,ratings))

        elif mode=="C2": # nom -> capitale
            capitale = df.at[pays,"Capitale"]
            answer = input_with_quit(f"Capitale de {pays}?")
            if answer == capitale:
                    print("Correct")
                    ratings(confirm_rating(rrsr.RATING_GOOD,ratings))
            else:
                    print(f"Incorrect: {capitale}")
                    ratings(confirm_rating(rrsr.RATING_AGAIN,ratings))
    pass
