import pandas as pd

history = pd.read_csv(r"C:\Users\rrrad\AppData\Local\RadoTheProgrammer\qpdm\deck\history.csv", index_col=0)

rated = history[history["Rating"].isin([0, 1, 2, 3])].copy()
rated["_datetime"] = pd.to_datetime(rated["Datetime"])
first = rated.sort_values("_datetime").groupby(level=0, sort=False).first()

cards1 = first[first.index.str.endswith("1")].copy()
cards1["complement_rating"] = first["Rating"].reindex(
    cards1.index.str[:-1] + "2"
).to_numpy()

rating_combinations = pd.crosstab(
    cards1["Rating"],
    cards1["complement_rating"],
).reindex(index=[0, 1, 2, 3], columns=[0, 1, 2, 3], fill_value=0)

print(rating_combinations)