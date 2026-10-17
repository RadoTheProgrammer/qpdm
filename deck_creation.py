import pandas as pd
import numpy as np
import rrsr
import random
DECALAGE = 5
df = pd.read_csv("stats.csv")

u = np.random.random(len(df))
keys = -np.log(u) / df["Autres"].to_numpy()
df2 = df.iloc[np.argsort(keys)]

deck = rrsr.Deck("data")

cards2 = []
with deck:
    for pays in df2["Pays"]:
        for mode in ["P1", "D1", "C1"]:
            deck.add(f"{pays}_{mode}")

    cards2 = []
    for pays in df2["Pays"]:
        cards2.extend([f"{mode}2_{pays}" for mode in ("P","D","C")])
    np.random.shuffle(cards2)

    for card in cards2:
        deck.add(card)
