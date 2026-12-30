#!/usr/bin/env python3
"""Break an Egyptian pound amount into notes and coins, or add up a till.

    python cash.py 1347.25
    python cash.py --count 200:6 100:1 20:2 5:1 1:2 0.25:1

Denominations are the ones the Central Bank of Egypt issues today: the 200, 100,
50, 20, 10, 5 and 1 pound notes and the 1 pound, 50 piastre and 25 piastre coins
(see README.md). The smallest coin is 25 piastres, so an amount that is not a
multiple of 25 piastres cannot be paid in cash, and is refused rather than rounded.
"""

import argparse
import sys
from decimal import Decimal, InvalidOperation

# (piastres, how it is written)
DENOMINATIONS = (
    (20000, "200 pounds"),
    (10000, "100 pounds"),
    (5000, "50 pounds"),
    (2000, "20 pounds"),
    (1000, "10 pounds"),
    (500, "5 pounds"),
    (100, "1 pound"),
    (50, "50 piastres"),
    (25, "25 piastres"),
)
SMALLEST = 25

ARABIC_INDIC = "٠١٢٣٤٥٦٧٨٩"
EXTENDED_ARABIC_INDIC = "۰۱۲۳۴۵۶۷۸۹"


def parse_piastres(text):
    """Read an amount as a whole number of piastres, or say why it cannot be paid."""
    cleaned = text.strip()
    for index, digit in enumerate(ARABIC_INDIC):
        cleaned = cleaned.replace(digit, str(index))
    for index, digit in enumerate(EXTENDED_ARABIC_INDIC):
        cleaned = cleaned.replace(digit, str(index))
    cleaned = cleaned.replace(",", "").replace(" ", "")
    try:
        amount = Decimal(cleaned)
    except InvalidOperation:
        raise ValueError("not an amount: %r" % text)
    if amount < 0:
        raise ValueError("amount is negative: %r" % text)

    piastres = amount * 100
    if piastres != piastres.to_integral_value():
        raise ValueError("%r is smaller than one piastre" % text)
    piastres = int(piastres)
    if piastres % SMALLEST:
        raise ValueError("%r cannot be paid in cash: the smallest coin is 25 piastres" % text)
    return piastres


def breakdown(piastres):
    """The fewest notes and coins that make this amount."""
    pieces = []
    left = piastres
    for value, name in DENOMINATIONS:
        count, left = divmod(left, value)
        if count:
            pieces.append((value, name, count))
    return pieces


def show(piastres):
    return "{:,.2f}".format(Decimal(piastres) / 100)


def describe(text):
    piastres = parse_piastres(text)
    pieces = breakdown(piastres)
    lines = ["%s EGP" % show(piastres)]
    for value, name, count in pieces:
        lines.append("  %-12s x %-3d = %s" % (name, count, show(value * count)))
    total_pieces = sum(count for _, _, count in pieces)
    lines.append("  %d piece%s" % (total_pieces, "" if total_pieces == 1 else "s"))
    return "\n".join(lines)


def count_till(items):
    """Add up a till from counts: '200:6 100:1 20:2' means six 200s, one 100, two 20s."""
    known = {value for value, _ in DENOMINATIONS}
    total = 0
    for item in items:
        if ":" not in item:
            raise ValueError("write a count as VALUE:COUNT, for example 200:6, not %r" % item)
        value_text, count_text = item.split(":", 1)
        value = parse_piastres(value_text)
        if value not in known:
            raise ValueError("%s is not an Egyptian note or coin" % show(value))
        try:
            count = int(count_text)
        except ValueError:
            raise ValueError("the count must be a whole number, not %r" % count_text)
        total += value * count
    return total


def main(argv=None):
    parser = argparse.ArgumentParser(description="Break Egyptian pounds into notes and coins.")
    parser.add_argument("amount", nargs="*", help="one or more amounts, for example 1347.25")
    parser.add_argument("--count", nargs="+", metavar="VALUE:COUNT",
                        help="add up a till instead, for example 200:6 100:1 20:2")
    args = parser.parse_args(argv)

    if args.count:
        try:
            total = count_till(args.count)
        except ValueError as problem:
            raise SystemExit(str(problem))
        print("till total: %s EGP" % show(total))
        return 0

    if not args.amount:
        parser.error("give at least one amount, or --count")

    failed = False
    for text in args.amount:
        try:
            print(describe(text))
        except ValueError as problem:
            print("%s: %s" % (text, problem))
            failed = True
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
