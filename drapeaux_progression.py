import rrsr

deck = rrsr.Deck("deck")

print(deck.cards)

status_by_country = (
    deck.cards.loc[deck.cards.index.str.endswith(("_D1", "_D2")), ["Status"]]
    .assign(
        country_name=lambda cards: cards.index.str.rsplit("_", n=1).str[0],
        mode=lambda cards: cards.index.str.rsplit("_", n=1).str[1],
    )
    .pivot(index="country_name", columns="mode", values="Status")
    .rename(columns={"D1": "status_D1", "D2": "status_D2"})
    .rename_axis(columns=None)
    .reset_index()
)
status_by_country = status_by_country[
    ["country_name", "status_D1", "status_D2"]
]

print(status_by_country)