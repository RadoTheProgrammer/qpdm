import unittest

from card_ordering import order_card_names


class CardOrderingTests(unittest.TestCase):
    def test_skips_unknown_names_and_keeps_unlisted_cards(self) -> None:
        self.assertEqual(
            order_card_names(
                ["France_P2", "Congo_P2", "France_D2", "Extra_C1"],
                ["France_P2", "Missing_P2", "Congo_P2"],
            ),
            ["France_P2", "Congo_P2", "France_D2", "Extra_C1"],
        )

    def test_preserves_deck_order_for_cards_not_in_preferred_order(self) -> None:
        self.assertEqual(
            order_card_names(
                ["A", "B", "C", "D"],
                ["C", "A"],
            ),
            ["C", "A", "B", "D"],
        )


if __name__ == "__main__":
    unittest.main()
