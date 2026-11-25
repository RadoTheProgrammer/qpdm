import pandas as pd
import numpy as np
import rrsr
import random
import matplotlib.pyplot as plt
DECALAGE = 21
df = pd.read_csv("assets/data.csv", encoding="utf-8-sig")

u = np.random.random(len(df))
keys = -np.log(u) / (df["Autres"]**10).to_numpy()
df2 = df.iloc[np.argsort(keys)]
df2 = df.sort_values(by="Autres", ascending=False)
df2["mean5"] = df2["Autres"].rolling(25).mean()


deck = rrsr.Deck("assets/deck10")

cards = []
cards_ram = []
for i,pays in enumerate(df2["Pays"]):
    for mode in ["P2", "D2", "C2"]:
        card_name = f"{pays}_{mode}"
        cards.append(card_name)
        cards_ram.append(card_name)
        if i>= DECALAGE:
            icard = random.randrange(DECALAGE)
            card_name2 = cards_ram[icard][:-1] + "1"
            #cards.append(card_name2)
            del cards_ram[icard]

random.shuffle(cards_ram)
for card in cards_ram:
    cards.append(card[:-1] + "1")
with open("assets/cards_order.txt", "w") as f:
    for card in cards:
        f.write(card + "\n")
