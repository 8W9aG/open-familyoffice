# Buy no in Kalshi's mid-priced Fed, CPI, payrolls and GDP markets, against the takers' YES optimism

Draw `draw-1203191842`: an explore draw for a daily strategy in the prediction markets market. This thesis was written before any test. The draw suggested Polymarket's daily Bitcoin markets first, but the contract replay reads only Kalshi (`open_familyoffice/event_replay.py`, #1490, #1496). So this unit uses Kalshi's Fed, CPI, payrolls and GDP series. The existing Kalshi units buy favourites by price, fade or follow a price move, or read taker flow. None of them buys one side, no, at every mid price. This unit tests only that.

## The claim

Kalshi's takers buy yes more often than yes settles, in macro markets too. So the yes price of a mid-priced Kalshi Fed, CPI, payrolls or GDP market is too high, and its no side is too cheap. Buying no at a yes price from 30c to 70c, as a taker, and holding it to settlement, earns more than the bill rate after Kalshi's fees.

## The mechanism

Bartlett and O'Hara (2026) find that "traders systematically overbet YES in markets that predominantly settle NO". The optimism is largest in single-name markets, but they find it in broad-based markets too, a group that includes Fed decisions, CPI and GDP: there, takers buy yes on 53.2% of trades (56.3% by volume), but only 38.4% of the markets settle yes (39.1% by volume). A taker who buys yes pays for an event that happens less often than the takers act as if. The makers who sell yes to them earn this "YES-optimism tax". A taker who buys no at those prices should earn a share of it too, if the price does not already show it. The losers are the yes takers.

The contrary evidence, known before this test: the same paper finds broad-based markets "essentially calibrated", with a gap of only +0.2 percentage points between price and outcome, and makers win only 53.9% of broad-based markets. A gap between the yes-buying rate and the yes-settlement rate is not by itself a mispricing: a market whose yes price is 30c should settle yes 30% of the time. So the source itself predicts a small edge here, perhaps too small to pay a taker's fee. `kalshi-taker-flow-fade` found that buying against one-sided taker flow earned +8.5% a dollar staked, but it was rejected.

## The sources

- Bartlett, R. and O'Hara, M. (2026), "Adverse Selection in Prediction Markets: Evidence from Kalshi", working paper, Stanford Law School and Cornell University. Its data run "from July 2021 through March 11, 2026" (its sample end). Its first version is dated 16 April 2026 (the version read is dated 2 July 2026). The NBER copy is at `https://conference.nber.org/conf_papers/f243677.pdf`, and SSRN posted it on 21 April 2026.
- Bürgi, Deng and Whelan (2025), "Makers and Takers: The Economics of the Kalshi Prediction Market", UCD WP25/19, reviewed in `docs/literature/kalshi-makers-takers.md`. It finds that takers lose much more than makers.

## The exact rule

- **Markets:** each Kalshi market of the Fed decision (`KALSHI-FED`), CPI (`KALSHI-CPI`), payrolls (`KALSHI-PAYROLLS`) and GDP (`KALSHI-GDP`) series.
- **When:** each day at 00:00 UTC, for each open market that closes within 30 days (`days_to_close: 30`).
- **Signal:** when the last traded yes price is from 30c to 70c (`low: 0.30`, `high: 0.70`), buy no. Outside that band, buy nothing: the favourite units test the extreme prices.
- **Size:** each order spends 2% of the bankroll (`stake: 0.02`). The replay fills it as a taker, at the prices of later trades in which a taker bought no, within a day, and pays Kalshi's taker fee. It buys a market at most once, and holds it to its payout.
- **Benchmark:** cash.

## The result expected, and what refutes it

Expected: a positive return a dollar staked after fees, a return a year above bills', and an edge that holds after the source's sample end of 11 March 2026.

Refuted: a return a dollar staked at or below zero after fees, or a return a year at or below bills'. That would say that the yes price of a mid-priced Kalshi macro market already shows the takers' optimism, as the source's calibration finding says, or that the edge is smaller than a taker's fee and spread.
