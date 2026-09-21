import rrsr
import pandas as pd
import matplotlib.pyplot as plt
import geopandas as gpd
from shapely.geometry import Point
from PIL import Image
deck = rrsr.Deck("data")
world = gpd.read_file("custom.geo.json")

highlight = None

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
            mode="P2"
            if mode=="P1": # place sur la carte -> nom
                print("Quel est le nom de ce pays ?")

                fig, ax = plt.subplots()

                world.plot(ax=ax)
                country = world[world["name_fr"] == pays]

                country.plot(ax=ax, color="red", alpha=0.5)
                ax.set_aspect("equal", adjustable="box")
                plt.show()

                
                answer = input("Réponse : ")

                if answer==pays:
                    input("Correct!")
                else:
                    print(f"Incorrect! La bonne réponse est {pays}.")
                    user_country = world[world["name_fr"] == answer]
                    if user_country.empty:
                        input()
                    else:
                        fig, ax = plt.subplots()
                        world.plot(ax=ax)
                        user_country.plot(ax=ax, color="blue", alpha=0.5)
                        country.plot(ax=ax, color="red", alpha=0.5)
                        ax.set_aspect("equal", adjustable="box")
                        plt.show()
                        plt.close(fig)
                    pass
            elif mode=="P2": # nom -> place sur la carte
                print(f"Où se trouve {pays} ?")
                country = world[world["name_fr"] == pays]


                fig, ax = plt.subplots()

                world.plot(ax=ax)
                country = world[world["name_fr"] == pays]
                ax.set_aspect("equal", adjustable="box")
                fig.canvas.mpl_connect("motion_notify_event", on_mouse_move)
                hovered = pd.DataFrame()
                while hovered.empty:
                    point = plt.ginput(1)
                plt.close(fig)
                if hovered is country:
                    input("Correct!")
                else:
                    print(f"Incorrect! Tu as sélectionné {hovered['name_fr'].values[0]}")
                    fig, ax = plt.subplots()
                    world.plot(ax=ax)
                    country.plot(ax=ax, color="red", alpha=0.5)
                    ax.set_aspect("equal", adjustable="box")
                    plt.show()
                plt.close(fig)

                answer = input("Réponse : ")
            elif mode=="D1": # drapeau -> nom
                ...

            elif mode=="D2": # nom -> drapeau
                ...

            elif mode=="C1": # capitale -> nom
                ...

            elif mode=="C2": # nom -> capitale
                ...
        pass