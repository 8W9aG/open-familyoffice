# Long Treasuries for two days after an auction that dealers had to absorb

Draw: `draw-1218173628` (explore, bonds, hourly).

## In brief

- **Claim:** Treasuries recover most after the auctions that dealers had to absorb, so TLT beats bills in the two days after them.
- **Rule:** Hold TLT for 48 hours after a 10-, 20- or 30-year auction whose dealers' share is above its mean over eight auctions, else bills.
- **Result:** +0.2% a year against bills' +3.4% from 2020 to 2026, Sharpe −0.64, with a drawdown of 10%; rejected.

## The claim

After a 10-year, 20-year or 30-year Treasury auction in which primary dealers took a larger share of the competitive award than usual, `TLT` (iShares 20+ Year Treasury Bond ETF) earns more in the next 48 hours than bills. A rule that holds `TLT` only in those windows, and three-month bills at all other times, beats bills after costs and tax.

## The mechanism

Lou, Yan and Zhang (2013) find that Treasury yields rise in the days before an auction and fall in the days after it. Their reading: dealers have limited capital to carry new supply. They take the supply at the auction and sell it on to end investors over the following days. The price must fall to pay them for that risk, and it recovers as the inventory leaves their books.

The dealers' share of the award measures how much inventory they must carry. When indirect and direct bidders (end investors) take most of an auction, the dealers have little to distribute, and little concession is left to recover. When the dealers take a large share, the end investors stayed away at the auction price. The dealers must then sell the bonds on, and the price recovers as they do. So the recovery after an auction should be largest after the auctions that dealers had to absorb.

Who loses: the end investors who buy from the dealers after the auction, at prices that still include part of the concession, and the dealers' own hedges. The rule is paid for carrying duration risk in the hours when dealers are most eager to give it up.

The dealers' share has fallen for decades, from about half of an auction in the 2000s to under a fifth in the 2020s. So a fixed threshold would select only the early years. The rule compares each auction with the mean of the last eight auctions of its own term.

## The sources

- **Lou, Yan and Zhang (2013),** "Anticipated and Repeated Shocks in Liquid Markets", *Review of Financial Studies* 26(8), 1891–1912. This is the main source. Its sample ends on 2008-06-30, and it was published online on 2013-06-17, as `tlt-post-auction`'s write-up records from the authors' copy and the journal page. #1376 plans its review. The conditioning on the dealers' share is my own extension. The paper ties the pattern to dealers' inventory, but I don't know that it tests the dealers' share of an auction as a signal.
- **The related units.** `tlt-post-auction` held `TLT` for 5 days after each 10-, 20- and 30-year auction, on daily bars. It was rejected: Sharpe +0.20 against `TLT`'s +0.14, with most of its lead before mid-2008. `tlt-auction-intraday-pressure` traded the auction day's hours and was rejected too. This unit asks whether the result of the auction separates the windows that recover from those that don't.
- **The data.** `macro-calendar`'s `result.note-10y`, `result.bond-20y` and `result.bond-30y`, from Fiscal Data and TreasuryDirect (#1395). Each auction's `dealers` field is the dealers' share of the competitive award, known at the auction's close.

## What the dependency graph says

`docs/tickers/TLT.md` (data through 2026-12-16), section 4: the latest build has no usable edge into `TLT`. The draw's suggested edges from the 2020 build go into `VWEHX` and `HYG`, not `TLT`. So the thesis uses no edge, and it neither agrees nor disagrees with the graph.

## The exact rule

- Ticker: `TLT`, with hourly bars from `alpha-vantage-intraday` from July 2002. Horizon: `hourly`. Benchmark: cash (`DTB3`), because the rule is in bills most of the time.
- For each of the three terms, `note-10y`, `bond-20y` and `bond-30y` (reopenings count with their first issue):
  - the auction's result is out in the last `hold_hours` = 48 hours: `after(macro-calendar, result.<key>, 48)`, and
  - the dealers' share of that auction is above the mean of the dealers' share over the last `auctions` = 8 auctions of the same term, itself included: `series(result.<key>, dealers) > mean(series(result.<key>, dealers), 8)`.
- Hold `TLT` long while either of the three conditions holds, else bills. Sizing: `weights: equal`, `side: long`.
- No parameter is tuned. 48 hours is about two sessions, inside the paper's 5-day window after the auction, and shorter, so that the hold ends while most of the recovery should remain. Eight auctions is about eight months for each term, so the mean follows the slow fall in the dealers' share.

## The result expected, and what refutes it

Expected: about half of the about 36 auctions a year pass the gate, so the rule holds `TLT` about 18 times a year for two sessions each, about 14% of the time. Each window should earn more than a random two days in `TLT`. The return a year above bills will be small, because the rule is mostly in bills.

Refuted if any of these holds:

1. The net return a year is not above bills', or the verdict is not `candidate` (the deflated Sharpe ratio, StepM and the excess after costs and tax).
2. The edge does not hold after the source's sample end (2008-06-30): the `after the source` check shows a mean excess over the benchmark at or below 0.
3. As a diagnostic, not a gate: the windows after auctions with a low dealers' share earn as much as those after a high one. Then the dealers' share adds nothing to `tlt-post-auction`.

## The test and the result

Backtested in `backtests/tlt-dealer-heavy-auction-hourly.json` from 2020-12-21 to 2026-12-17, 10,527 hourly bars. A second trial, `tlt-dealer-heavy-auction-10y-30y`, was added after this run, so the record counts 2 trials in the family.

**Verdict: `rejected`.** The thesis is refuted.

| | This rule, net | Bills (the benchmark) |
| --- | --- | --- |
| Return a year | +0.2% | +3.4% |
| Sharpe ratio | −0.64 | |
| Largest loss | 10.3% | |

- **The run is short.** The rule reads all three terms, and a branch with no value stops the rule. The 20-year bond came back in May 2020, so its mean over eight auctions has a value only from December 2020. The years from 2008, when the data first give the dealers' share, are lost. `tlt-dealer-heavy-auction-10y-30y` drops the 20-year term to test them.
- **In the market** for 9.3% of the bars (983). The mean return in those bars was −0.018% a bar. The exposure null's p-value is 0.89, so random windows of the same length did as well.
- **Checks failed:** deflated Sharpe ratio (0.04 against 0.95, over 2 trials), StepM, and the excess after costs and tax (−0.000049 a period). The costs took 40% of the Sharpe ratio before costs, over Carver's limit of a third.
- **After the source** (Lou, Yan and Zhang 2013, sample end 2008-06-30): the whole run is after it. The mean excess over bills is −0.000017 a period, so the check fails.
- **The diagnostic**, from the same data as the second trial: after an auction with a high dealers' share, `TLT`'s return over the next 48 hours averaged +9.0 bp (standard error 9.8 bp, 171 auctions of the 10- and 30-year terms from late 2008). After a low share it averaged +9.3 bp (7.8 bp, 257 auctions). So the dealers' share adds nothing to the plain window after an auction that `tlt-post-auction` tested.

## What it did without

- **The tail.** A weak auction is usually measured by its tail, the high yield less the when-issued yield just before the close. Neither source has the when-issued yield (#1395), so the dealers' share stands in. It is a cruder measure, because the dealers' share also moves with how many indirect bidders came for reasons that are not the price.
- **The bond itself.** `TLT` holds bonds of 20 years and more, not the on-the-run note just auctioned. A 10-year auction moves `TLT` only through the curve.

## Literature issues

None opened. #1376 already plans the review of Lou, Yan and Zhang (2013), and #1810 the review of Fleming, Liu and Nguyen (2026) on intraday pressure around auctions.
