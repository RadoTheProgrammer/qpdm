from collections.abc import Iterable


def order_card_names(card_names: Iterable[str], preferred_names: Iterable[str]) -> list[str]:
    card_names = list(card_names)
    available_names = set(card_names)
    ordered_names: list[str] = []
    ordered_set: set[str] = set()

    for name in preferred_names:
        if name in available_names and name not in ordered_set:
            ordered_names.append(name)
            ordered_set.add(name)

    ordered_names.extend(name for name in card_names if name not in ordered_set)
    return ordered_names
