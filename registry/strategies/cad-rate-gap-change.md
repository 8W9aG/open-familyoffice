# The Canadian dollar with the change in the rate gap

## The claim

When the Canadian short rate rose against the US short rate over the last three months, `CADUSD` keeps rising, and when it fell, `CADUSD` keeps falling. So a rule that holds `CADUSD` long after the gap rose and short after it fell, and checks this each day, earns a higher Sharpe ratio than holding the pair. The Sharpe ratio is after spreads, commission and carry.

## The mechanism

- **Central banks move rates in steps.** The Bank of Canada and the Federal Reserve usually change their rates in a series of moves in one direction. So a gap that widened in the last quarter is likely to widen more. If the market prices the next moves too slowly, the currency whose rate rises keeps gaining.
- **Carry follows the gap.** A higher Canadian rate raises the carry that a long position earns (#1081). The carry review finds that carry predicts currency returns ([review](../../docs/literature/carry.md)). A change in the gap is a change in that carry, and investors who chase carry move into the currency after the gap moves.
- **Who loses.** Holders of the pair who price the rate path from the current gap only, and who sell the currency of the bank that is still tightening.

## The sources

- **The main source** is the idea "The change in the rate gap, on one pair" in section 8 of the research report on `CADUSD` (`docs/tickers/CADUSD.md`, `data_through: 2026-12-11`). The report reads the full history up to its `data_through`, so this idea carries hindsight. The spec sets `source` with `sample_end: 2026-12-11`, so the span after the source is about zero.
- **The carry review** (`docs/literature/carry.md`) gives the channel. It tests the level of carry, not its change, and not one pair.
- **A related rejected unit:** `fx-carry-change` ranked seven dollar pairs each quarter by the change in their carry over 63 days, and held the top two long and the bottom two short. It was rejected, with a Sharpe of −0.07 against its benchmark's +0.22. This rule differs: one pair, its own sign and not a rank, and a check each day, not each quarter. The report calls it a different form, not a revision, so the spec names no `family`.

No source gives a sample end or a publication date for this rule.

## Why this idea, and not the first one

The draw's first idea for `CADUSD` was its Bank of Canada and FOMC decision days. That idea needs `macro-calendar/boc.decision`, and its pull still fails with HTTP 403 (#2898, open). The third idea, out in turbulent conditions, is `cad-out-in-turbulent`, already tested. The fourth idea waits for the review of #2585. So this thesis takes the second idea. It was written before any test of it.

## What the dependency graph says

Section 4 of the report says that the latest build has no usable edge into `CADUSD`. The 2020-01-01 build that this draw suggests has edges into `JPYUSD` and `CHFUSD` only. So the thesis uses no edge.

## The rule

- **Ticker:** `CADUSD`, at the daily horizon.
- **Score:** `difference(carry, lag(carry, 63))`: the carry now less the carry 63 bars before. The carry is the OECD's Canadian three-month interbank rate (`IR3TIB01CAM156N`) less the US one (`IR3TIB01USM156N`), each as it was known at the bar.
- **Sizing:** the whole book in the pair, on the side of the score's sign: long when the gap rose, short when it fell, and bills when it did not change. The rates are monthly, so the side changes at most once a month, when a new value is known.
- **Carry:** a long position earns the gap, and a short position pays it (#1081).
- **Benchmark:** `CADUSD` bought and held.
- **Parameters:** the window of 63 bars, about three months, from the idea. No other value is tried.

## The result expected, and what refutes it

- **Expected:** a Sharpe ratio above that of holding the pair, with most of the gain in the long cycles of rate moves, such as 2004 to 2006, 2017 to 2019 and 2022 to 2023.
- **Refuted** if the rule's Sharpe is not above the Sharpe of holding `CADUSD`, after spreads, commission and carry, over the whole sample. The idea also asks for this from `data_through` on, but that span is about one bar, so it can't judge.
