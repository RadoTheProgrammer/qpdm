import rrsr
import pandas as pd
import matplotlib.pyplot as plt
import geopandas as gpd
deck = rrsr.Deck("data")
world = gpd.read_file("custom.geo.json")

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
            pays,mode = card.name.split("_")
            if mode=="P1": # place sur la carte -> nom
                print("Quel est le nom de ce pays ?")
                country = world[world["name_fr"] == pays]


                fig, ax = plt.subplots()

                world.plot(ax=ax)
                country.plot(ax=ax, color="red", alpha=0.5)


                plt.show()

                answer = input("Réponse : ")

            elif mode=="P2": # nom -> place sur la carte
                print(f"Où se trouve {pays} ?")
                country = world[world["name_fr"] == pays]


                fig, ax = plt.subplots()

                world.plot(ax=ax)
                country.plot(ax=ax, color="red", alpha=0.5)


                plt.show()

                answer = input("Réponse : ")
        pass