import unittest

import cash


class ReadingAnAmount(unittest.TestCase):
    def test_pounds_and_piastres(self):
        self.assertEqual(cash.parse_piastres("1347.25"), 134725)

    def test_commas_are_ignored(self):
        self.assertEqual(cash.parse_piastres("1,347.25"), 134725)

    def test_arabic_indic_digits(self):
        self.assertEqual(cash.parse_piastres("١٣٤٧.٢٥"), 134725)

    def test_a_whole_amount(self):
        self.assertEqual(cash.parse_piastres("200"), 20000)

    def test_a_quarter_pound(self):
        self.assertEqual(cash.parse_piastres("0.25"), 25)

    def test_ten_piastres_cannot_be_paid(self):
        with self.assertRaises(ValueError) as caught:
            cash.parse_piastres("10.10")
        self.assertIn("25 piastres", str(caught.exception))

    def test_something_smaller_than_a_piastre_is_refused(self):
        with self.assertRaises(ValueError):
            cash.parse_piastres("0.001")

    def test_a_negative_amount_is_refused(self):
        with self.assertRaises(ValueError):
            cash.parse_piastres("-5")

    def test_a_word_is_refused(self):
        with self.assertRaises(ValueError):
            cash.parse_piastres("many")


class BreakingItDown(unittest.TestCase):
    def test_1347_25(self):
        pieces = cash.breakdown(134725)
        self.assertEqual([(value, count) for value, _, count in pieces],
                         [(20000, 6), (10000, 1), (2000, 2), (500, 1), (100, 2), (25, 1)])

    def test_the_pieces_add_up(self):
        for piastres in (25, 100, 275, 4975, 134725, 1000000):
            pieces = cash.breakdown(piastres)
            self.assertEqual(sum(value * count for value, _, count in pieces), piastres)

    def test_the_breakdown_really_uses_the_fewest_pieces(self):
        # brute force, so "fewest" is checked against every other way of paying
        values = [value for value, _ in cash.DENOMINATIONS]

        def fewest(piastres):
            best = {0: 0}
            for amount in range(25, piastres + 1, 25):
                best[amount] = min(best[amount - value] + 1
                                   for value in values if value <= amount)
            return best[piastres]

        for piastres in (25, 275, 4975, 25000, 52500, 134725):
            pieces = cash.breakdown(piastres)
            self.assertEqual(sum(count for _, _, count in pieces), fewest(piastres), piastres)

    def test_two_hundred_and_fifty(self):
        pieces = cash.breakdown(25000)
        self.assertEqual([(value, count) for value, _, count in pieces], [(20000, 1), (5000, 1)])

    def test_zero_gives_nothing(self):
        self.assertEqual(cash.breakdown(0), [])


class TheTill(unittest.TestCase):
    def test_counts_add_up(self):
        self.assertEqual(cash.count_till(["200:6", "100:1", "20:2", "5:1", "1:2", "0.25:1"]),
                         134725)

    def test_a_denomination_that_does_not_exist(self):
        with self.assertRaises(ValueError):
            cash.count_till(["3:2"])

    def test_a_count_that_is_not_a_number(self):
        with self.assertRaises(ValueError):
            cash.count_till(["200:many"])

    def test_an_item_without_a_count(self):
        with self.assertRaises(ValueError):
            cash.count_till(["200"])


class TheText(unittest.TestCase):
    def test_it_names_the_notes_and_the_total(self):
        text = cash.describe("1347.25")
        self.assertIn("1,347.25 EGP", text)
        self.assertIn("200 pounds", text)
        self.assertIn("25 piastres", text)
        self.assertIn("13 pieces", text)

    def test_one_piece_is_singular(self):
        self.assertIn("1 piece", cash.describe("0.25"))

    def test_formatting(self):
        self.assertEqual(cash.show(134725), "1,347.25")
        self.assertEqual(cash.show(25), "0.25")


if __name__ == "__main__":
    unittest.main()
