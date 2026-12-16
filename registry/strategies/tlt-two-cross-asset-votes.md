# Long Treasuries sized by two cross-asset votes

Draw `draw-1216025300`: a revise draw for a quarterly strategy, on `tlt-unless-both-cross-asset-signals-bearish`. This is a new trial in the family of `tlt-cross-asset-momentum`, its third. This thesis was written before any test.

## In brief

- **Claim:** Each of two signals, falling bonds and rising stocks over the year, should move half of a Treasury book.
- **Rule:** Each quarter, hold half of TLT for each vote: TLT's 252-day return above 0, SPY's at or below 0.
- **Result:** Sharpe -0.04 against TLT's +0.13 from 2002 to 2026, with a drawdown of 34% against 49%; rejected.

## What failed in the units it revises

`tlt-cross-asset-momentum` held TLT only while TLT's 12-month return was above SPY's. It was in TLT about a quarter of the time, and its verdict is rejected. `tlt-unless-both-cross-asset-signals-bearish` read the two signals by their signs, and held all of TLT unless both were bearish for bonds. It was in TLT 57% of the time, but its days in TLT earned nothing, and its Sharpe ratio was -0.03 against TLT's +0.13. Its verdict is rejected.

Both units are all in or all out. Each puts the whole book on one state of two signals, so one wrong state costs the whole book. The second unit was all in TLT when the two signals disagreed: a year of rising bonds and rising stocks, or the second half of 2022, when both had fallen. Its write-up names the missing piece: a position sized by the signals, as in time-series momentum, in place of a switch.

## The claim

Give TLT, the 20+ year Treasury ETF, half of the book for each of two votes, and keep the rest in three-month bills. The bond vote is for TLT when TLT's own 12-month return is above 0. The stock vote is for TLT when SPY's 12-month return is at or below 0. So the book is all in TLT when both votes are for it, half in TLT when they disagree, and all in bills when both are against it. This sized rule earns a higher Sharpe ratio than TLT held, with a smaller drawdown, because it holds less of TLT in the states where the signals are mixed.

## The mechanism

Pitkäjärvi, Suominen and Vaittinen (2020) give slow-moving capital as the cause. A fall in bonds draws money out of them for months. A rise in stocks lifts risk appetite and lowers the demand for safe assets, so money leaves bonds slowly. Each signal is a separate, weak prediction, so neither alone should move the whole book. A sum of the two votes lets each one move half of it. The ones who lose are holders who rebalance into long bonds on a fixed calendar after a year of falling bonds or rising stocks.

## The sources

- Pitkäjärvi, Suominen and Vaittinen (2020), "Cross-asset signals and time series momentum", Journal of Financial Economics 136(1), 63–85. As the units it revises record, the abstract says that "past equity market returns are negative predictors of future bond market returns". The full text was not read, so its sample end is not given, and the way it combines the two signals is not known. The sum of two equal votes is my construction. The split for the after-source check is at its publication, 2020.
- `docs/literature/time-series-momentum.md` (Moskowitz, Ooi and Pedersen 2012): the 12-month sign of an asset's own return predicts its next month's return, for bond futures among others.
- `tlt-unless-both-cross-asset-signals-bearish` and `tlt-cross-asset-momentum`: the units this revises.

## What the dependency graph says

There is no research report for TLT (`docs/tickers/TLT.md` does not exist), and the suggested edges from the 2020-01-01 build name no edge into TLT. The rule rests on the paper, not on a graph edge, so it names no `edges`.

## The exact rule

- Ticker traded: TLT. Signal ticker: SPY, read with `ticker()`, listed in `tickers` only so that the rule can read it. A when-clause true only on TLT keeps SPY out of the book (#1411), as in the units it revises.
- Horizon: quarterly, on daily bars.
- Bond vote: `return(price, lookback) > 0`, with `lookback: 252` daily bars.
- Stock vote: `return(ticker(SPY), lookback) <= 0`, with the same lookback.
- Sizing: TLT's share is 1 − ½·(not the bond vote) − ½·(not the stock vote), as a `scale`, so 1, ½ or 0. The rest is in bills.
- The lookback and the two signals are those of the unit it revises, so the one change is the sizing.
- Benchmark: TLT bought and held.

## The result expected, and what refutes it

Expected: a mean share of TLT of about 0.5. Half in TLT through the years of rising bonds and rising stocks, and through the second half of 2022, where the unit it revises was all in. All out in the first half of 2022 and in 2013–2014. A volatility well below TLT's, and a net Sharpe ratio above TLT's, with a smaller drawdown.

Refuted if the net Sharpe ratio is at or below TLT held's, or the deflated Sharpe ratio, counted over the family's three trials, is below the harness's level.

## The result

The harness says **rejected**. Run on 2002-10-02 to 2026-12-15, 6,090 daily periods, as the third trial in the family of `tlt-cross-asset-momentum`.

| Metric | Strategy, net | TLT bought and held |
| --- | --- | --- |
| A year | +1.2% | +2.6% |
| Volatility | 7.7% | 14.2% |
| Sharpe ratio | -0.04 | +0.13 |
| Max drawdown | -33.6% | -48.9% |

- The deflated Sharpe ratio is 0.341 over 3 trials, against the level of 0.95. StepM does not reject zero alpha. Its excess over TLT after costs and tax is negative. These are the failed gating checks.
- Its mean share of TLT is 0.34, below the 0.5 expected, and it holds some TLT 57% of the time, as the unit it revises does. Its days in TLT earned nothing: the in-market return is -0.002% a day, and the exposure null puts it at the 15th percentile of random holdings with the same exposure (p = 0.85).
- The sizing halved the cost of each wrong state, and it halved the gain of each right one. Its volatility is 7.7%, against 11.4% for the unit it revises, but its return a year is +1.2% against +0.8%, so its Sharpe ratio is no better (-0.04 against -0.03).
- The two votes still left TLT before its rallies. It made -3% in 2010 and -1% in 2011, against +8% and +33% for TLT, and +7% in 2014 against TLT's +27%.
- The state that both votes favour went against it once, and that cost the most. It was all in TLT for 2009, after a year of rising bonds and falling stocks, and lost 22% with TLT as stocks recovered.
- **2022, the one event since publication, went better than in the unit it revises.** It was out in the first half of 2022 (+0.3% against TLT's -22.0%). From July 2022 to July 2023 it was half in TLT when the unit it revises was all in, and made -2.5% against TLT's -8.2%. Its 2022 return was -5.5%, against -12.8% for the unit it revises, -31.5% for TLT, and +2% for `tlt-cross-asset-momentum`.
- **After the paper's publication** (2020-12-31), over 1,495 periods, its Sharpe ratio is +0.04, against -0.48 for TLT held, -0.36 for the unit it revises and +0.40 for `tlt-cross-asset-momentum`. Before it, its Sharpe ratio is 0.22 against TLT's 0.52. So the edge after the source holds against TLT, but only over one bond bear market, and it is below the family's first trial.
- Costs are 0.2% of capital.

Refuted. Its net Sharpe ratio is below TLT held's, and the DSR is far below the level. Sizing by the votes made the rule less volatile, but not more accurate: the two signals did not predict TLT's next quarter on the 2002 onward sample, so a sum of them did not either. The rerun of the family for its three trials keeps each earlier verdict: `tlt-cross-asset-momentum` is rejected (DSR 0.208), and `tlt-unless-both-cross-asset-signals-bearish` is rejected (DSR 0.360).

## What it had to do without

- The paper's own construction: its full text was not read, so its lookback, its sample end and how it combines the two signals are unknown. The sum of two equal votes is my construction.
- Data before TLT's listing in 2002: the 1994 bond rout is not in the sample. A long Treasury total-return series from before 2002, recorded under `wanted`, would test the votes there.
- A short side: the paper's signals are for long and short positions in bond futures, and this rule only holds TLT or bills.

## Literature issues

None opened. The paper is already named in the units this revises, and the run is unattended, so no new source was read. `docs/literature/time-series-momentum.md` covers Moskowitz, Ooi and Pedersen (2012).
