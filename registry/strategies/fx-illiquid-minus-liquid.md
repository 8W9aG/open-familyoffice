# Illiquid minus liquid currencies, by volatility, weekly

## In brief

- **Claim:** The two most volatile G10 currencies against the dollar earn a liquidity premium over the two calmest.
- **Rule:** Each week, hold the two currencies of highest 63-day volatility long and the two of lowest volatility short, at equal weights.
- **Result:** +2.2% a year against bills' +1.8% a year from 2003 to 2026, with a Sharpe of +0.11 and a drawdown of 7.3%; rejected.

## The claim

Among seven G10 currencies against the US dollar, the currencies whose prices move the most each day are the least liquid. A weekly book that holds the two most volatile long and the two least volatile short earns a liquidity premium over cash.

## The mechanism

Mancini, Ranaldo and Wrampelmeyer (2013, `docs/literature/fx-liquidity.md`) find that FX liquidity falls together across pairs in a crisis. High-rate currencies such as AUD and NZD lose the most liquidity then, and low-rate currencies such as JPY and CHF hedge it. Their factor IML holds the two least liquid currencies long and the two most liquid short. They write that the result suggests "that liquidity risk is priced in currency returns". An investor who holds IML takes the risk that the long side falls and costs more to sell when every dealer wants out. The investor is paid by those who pay for the hedge: holders of yen and francs who accept a lower return for the insurance.

One of the paper's liquidity measures is price dispersion, from realised volatility. Yahoo's FX bars have no high or low after 2010-08-04, and no spreads, so this rule ranks the currencies on the volatility of their daily closes. That is a proxy for illiquidity, not the paper's measure from one-second EBS data.

## The sources

- **The main source.** Mancini, Ranaldo and Wrampelmeyer, "Liquidity in the Foreign Exchange Market", *The Journal of Finance* 68(5), 2013. Its data run from January 2007 to December 2009, so its sample end is 2009-12-31. It was published in 2013; the literature page gives the volume and year, not the day. The spec sets `sample_end: 2009-12-31` and `published: 2013`.
- **What the review warns.** The paper never estimates IML's mean return or its Sharpe ratio. IML correlates 0.92 with the carry factor, so this sort may be carry under another name. Its sample holds one crisis.

## What the dependency graph says

No ticker report exists for these seven pairs in `docs/tickers/`. The draw suggested five edges from the build as of 2020-01-01: USDCHF, DEXSZUS and the US three-month interbank rate lead CHFUSD, and micro gold futures and MO lead JPYUSD. Each is a lead of one pair's own return. This rule ranks pairs on their volatility, so it uses none of these edges, and none agrees or disagrees with it.

## The rule

- **Tickers:** AUDUSD, EURUSD, GBPUSD, NZDUSD, CADUSD, CHFUSD and JPYUSD. Each is the price of one foreign currency in US dollars, so a long position is long that currency.
- **Score:** the volatility of the daily closes over the last `window: 63` bars.
- **Sizing:** each week, the two currencies with the highest score long and the two with the lowest short, at equal weights (`top: 2`, `side: long_short`).
- Each pair earns or pays its OECD three-month carry, and pays its spread and IBKR's FX commission. The benchmark is cash.
- One trial. The window of 63 bars and the two currencies on each side are fixed before the test. The paper uses two on each side of nine.

## The result expected, and what refutes it

I expect a small positive mean over cash, with a Sharpe ratio from 0 to 0.3, and large losses in 2008 and in March 2020, as for carry. The thesis is refuted if the book's mean return is not above cash's over the full sample, or if its mean excess after 2009 is not above 0.

## The test

`uv run python scripts/backtest.py fx-illiquid-minus-liquid` ran one trial on daily bars from 2003-12-23 to 2026-12-10 (5,977 periods). The book rebalances each week, at unit gross, and each pair earns or pays its carry.

| Measure | The book | Cash |
| --- | --- | --- |
| Return a year | +2.3% | +1.8% |
| Volatility a year | 4.3% | — |
| Sharpe ratio | +0.12 | — |
| Maximum drawdown | 7.3% | 0.0% |
| Deflated Sharpe ratio, 1 trial | 0.72 | — |

The verdict is **rejected**. The mean excess over cash is above 0, but the deflated Sharpe ratio is 0.72, under the level of 0.95, and StepM does not reject a zero alpha. Costs take 23% of the Sharpe ratio before costs. The book's beta to the US stock market is 0.05, and its alpha on the Carhart factors isn't significant.

**After the source.** The harness splits the run at the paper's sample end, 2009-12-31. Before it, the mean excess over cash was about −0.4% a year, from 2004 to 2009. After it, the mean excess was about +0.8% a year. So the edge held in sign after the source's date, but it is small.

**Did the thesis hold?** The test did not refute it as I stated it: the mean is above cash over the full sample, and after 2009. But the premium is too small to tell from 0. The sort lost money over cash from 2004 to 2009, a span that holds the paper's sample and the crisis of 2008. That agrees with the paper's point that the illiquid currencies fall when liquidity dries up, but the book earned too little in calm years to pay for that loss. The book's volatility, 4.3% a year, is low for a long-short book of currencies. The record doesn't say which currencies it held each week, so I don't know why.

## What it had to do without

- **The paper's measure of liquidity.** Mancini, Ranaldo and Wrampelmeyer measure liquidity from one-second EBS quotes and trades. Yahoo gives only daily closes, with no high or low after 2010-08-04, so the rule sorts on the volatility of daily closes. That is the paper's price-dispersion measure in its crudest form, and it may sort on carry or on risk more than on liquidity.
- **A small universe.** Seven currencies, with two on each side. The paper used nine, also with two on each side.
- **Spreads.** Each pair's spread is the tastyfx minimum from 2010-09 on (#1358), and an estimate before then. The paper finds that spreads rose about twentyfold in October 2008, so the costs in the crisis are too low here.

## Datasets that would help

Recorded under `wanted` in the spec: daily quoted and effective spreads for the G10 dollar pairs from EBS or LSEG, which would let the rule sort on IML's own measure, and daily highs and lows after 2010, for a range-based spread estimate such as Abdi and Ranaldo's (`docs/literature/abdi-ranaldo-chl-spread.md`).

## Literature

The main source has a page, `docs/literature/fx-liquidity.md`, and Abdi and Ranaldo has one too. So I opened no literature issue.

## Rerun with a spread in every month (2026-12-27, #1358)

Yahoo's daily bars of a currency pair have no high or low after 2010-08-03, so the harness can't estimate a spread from them. The registry's quoted spreads held only from 2024. So each fill of a pair from 2010-09 to 2023-12 paid no spread. The quoted spreads now hold from 2010-09-01 (`registry/README.md`, `spread`). Only a fill before that date still pays an estimate from the bars' ranges, so an older remark here on estimated spreads up to 2024 holds only up to 2010-08. Both runs end on the same bar.

| | Before | After |
|---|---|---|
| Verdict | rejected | rejected |
| Return a year, net | +2.21% | +2.16% |
| Sharpe ratio, net | +0.120 | +0.108 |
| Maximum drawdown | -7.3% | -7.3% |
| Costs, of capital | 18.3% | 19.6% |
| Deflated Sharpe ratio | 0.718 | 0.698 |

The verdict does not change.
