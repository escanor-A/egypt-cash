# egypt-cash

Break an Egyptian pound amount into the notes and coins that make it, or add up a till.

```bash
python cash.py 1347.25
```

```
1,347.25 EGP
  200 pounds   x 6   = 1,200.00
  100 pounds   x 1   = 100.00
  20 pounds    x 2   = 40.00
  5 pounds     x 1   = 5.00
  1 pound      x 2   = 2.00
  25 piastres  x 1   = 0.25
  13 pieces
```

```bash
python cash.py --count 200:6 100:1 20:2 5:1 1:2 0.25:1
```

```
till total: 1,347.25 EGP
```

## The problem

Egypt still runs on cash: the till at the end of the day, the change handed over at a kiosk, the envelope for a wedding, the float a driver starts with. Two questions come up constantly, and both are easy to get wrong by hand: what is the shortest set of notes and coins for this amount, and what does this pile of notes add up to.

There is also a fact people forget until it bites: the smallest coin in circulation is 25 piastres. An amount like 10.10 EGP cannot be paid in cash at all. This tool says so instead of rounding and pretending.

## What it does

- Breaks an amount into the fewest notes and coins, using the denominations the Central Bank of Egypt issues.
- Adds up a till from counts: `200:6` means six 200-pound notes.
- Refuses an amount that is not a multiple of 25 piastres, and says why.
- Reads amounts with commas or Arabic-Indic digits (`١٣٤٧.٢٥`).
- Works in piastres internally, as whole numbers, so no amount of money is ever a floating-point number.

## The denominations, and where they come from

Notes: 200, 100, 50, 20, 10, 5 and 1 pounds. Coins: 1 pound, 50 piastres, 25 piastres.

The source is the Egyptian pound article on Wikipedia, `https://en.wikipedia.org/wiki/Egyptian_pound`, read on 2026-12-30. Its summary box lists the frequently used banknotes as £1, £5, £10, £20, £50, £100 and £200, and the coins as 25 PT, 50 PT and £1, and the article states that the smallest denomination currently minted is the 25 piastre coin. There is no 1000-pound note; the largest is 200, which is why 1000 EGP comes out as five 200s and not one note.

## What it does not do

- It does not know what a particular shop, bank or ATM actually has. It gives the smallest set, not the available set.
- It does not round. An amount it cannot pay is refused, because rounding money silently is how tills end up short.
- It does not convert currencies, and it does not print a receipt.
- If the Central Bank withdraws or adds a denomination, the table in `cash.py` has to change; the tests pin the current set so the change is deliberate.

## Files

- `cash.py` - the tool, standard library only.
- `test_cash.py` - 21 tests, no network, including a brute-force check that the breakdown really uses the fewest pieces.

## Run the tests

```bash
python -m unittest -q test_cash
```
