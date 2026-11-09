import pandas as pd
import numpy as np
import rrsr
import random
import matplotlib.pyplot as plt
DECALAGE = 5
df = pd.read_csv("assets/data.csv")

u = np.random.random(len(df))
keys = -np.log(u) / (df["Autres"]**10).to_numpy()
df2 = df.iloc[np.argsort(keys)]
df2 = df.sort_values(by="Autres", ascending=False)
df2["mean5"] = df2["Autres"].rolling(25).mean()


plt.bar(range(len(df2)), df2["Autres"])
plt.bar(range(len(df2)), df2["mean5"])
plt.show()
deck = rrsr.Deck("assets/deck10")

cards2 = []

for pays in df2["Pays"]:
    for mode in ["P2", "D2", "C2"]:
        deck.add(f"{pays}_{mode}")

cards2 = []
for pays in df2["Pays"]:
    cards2.extend([f"{pays}_{mode}" for mode in ("P1","D1","C1")])
np.random.shuffle(cards2)

for card in cards2:
    deck.add(card)
