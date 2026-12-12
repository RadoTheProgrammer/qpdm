import pandas as pd
import rrsr

from platformdirs import user_data_path
import matplotlib.pyplot as plt

DATA_DIR = user_data_path(
    "qpdm",
    "RadoTheProgrammer",
    ensure_exists=True
)
DECK_DIR = DATA_DIR/"deck"
print(DECK_DIR)
deck = rrsr.Deck(DECK_DIR)


pd.set_option("display.max_rows", None)
pd.set_option("display.max_columns", None)
just_reviewing = deck.history_cards[deck.history_cards["Status"] == rrsr.STATUS_JUSTREVIEWING]
learned = deck.reviewing

n_learned = len(learned)
total = len(deck.cards)
deadline = "17-12-2026"
print(f"{n_learned}/{total} cards learned ({n_learned/total*100:.2f}%), remaining {total-n_learned} cards to learn ({(total-n_learned)/total*100:.2f}%)")
remaining = total-n_learned
days_left = (pd.to_datetime(deadline, format='%d-%m-%Y')-pd.Timestamp.now()).days
print(f"Remaining cards to learn: {remaining}, deadline: {deadline}, days left: {days_left}, cards/day: {remaining/days_left:.2f}, if tomorrow: cards/day: {remaining/(days_left-1):.2f}    ")
print(len(learned.index[~learned.index.isin(just_reviewing.index)]))


print(len(just_reviewing))

daily_counts = just_reviewing["Datetime"].dt.date.value_counts().sort_index()
plt.bar(daily_counts.index.astype(str), daily_counts.values)
plt.xticks(rotation=45, ha="right")
plt.tight_layout()
plt.show()