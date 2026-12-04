# BTC and ETH while the Baa credit spread isn't widening, checked weekly

Issue #1895: a revision of `crypto-credit-calm`, for a weekly strategy in the crypto market. It changes only the spread series. This thesis was written before any test.

## In brief

- **Claim:** Crypto falls when credit spreads widen, so holding it only while they don't beats holding it always.
- **Rule:** At the start of each week, hold BTC-USD and ETH-USD while the Baa spread is at or below its level 20 observations earlier, else bills.
- **Result:** RESULT_PENDING

## What failed in `crypto-credit-calm`

It read the ICE BofA US High Yield option-adjusted spread (`fred/BAMLH0A0HYM2`), of which FRED now serves only the last three years. So its test started in 2024 and covered none of the crypto falls of 2018, 2020 and 2022, when credit spreads widened. Those are the spells that the gate is meant to avoid. Its Sharpe ratio, 0.14, was below 1/N's 0.17, but a test with no credit stress can't tell a gate that works in stress from one that doesn't (#1895). The maintainer chose to switch to a free spread with full history.

## The claim

At the start of each ISO week, hold BTC-USD and ETH-USD in equal shares while Moody's Baa corporate bond yield less the 10-year Treasury yield (`fred/BAA10Y`) is at or below its level 20 daily values (about four weeks) earlier, and hold three-month bills while it is above. Out of the market while credit stress builds, the rule avoids part of the coins' worst falls, so its Sharpe ratio is higher and its drawdown smaller than holding both coins always.

## The mechanism

As in the parent. A credit spread rises when the balance sheets of dealers, funds and leveraged traders shrink, and they cut their riskiest positions first. Crypto has no cash flows to anchor its price and is held with high margin, so it depends more than other assets on their risk appetite. A widening of spreads over a month marks a spell in which risk is cut, and such spells last for weeks.

The Baa spread is an investment-grade spread. It widens in the same spells as the high-yield spread, but by less, so a 20-day change in it is noisier. That can make the gate switch more often than the parent's.

## The sources

- Gilchrist, S. and Zakrajšek, E. (2012). Credit spreads and business cycle fluctuations. *American Economic Review* 102(4).
- Adrian, T., Etula, E. and Muir, T. (2014). Financial intermediaries and the cross-section of asset returns. *The Journal of Finance* 69(6).
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies*. The contrary view: crypto had little exposure to traditional factors before 2018.
- `crypto-credit-calm`: the parent.

No source tests this exact rule, so the spec sets no `source`.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on daily bars.
- Horizon: weekly. The rule acts on the first bar of each ISO week.
- Data: FRED's `BAA10Y`, daily, read as known then through ALFRED's vintages.
- Signal: hold both coins while `series(fred.BAA10Y) <= lag(series(fred.BAA10Y), month)`, with `month: 20`, as in the parent.
- Sizing: equal weights, long only. When the gate is shut, the whole book is in bills.
- Benchmark: the default, 1/N of the two coins held long.
- Family: `crypto-credit-calm`, so this is trial 2 of the family.

## The result expected, and what refutes it

Expected: a total return a little below 1/N's, but a higher Sharpe ratio and a smaller maximum drawdown. The gate should be shut in much of March 2020 and in the spread's widening in 2022.

Refuted if the Sharpe ratio is at or below 1/N's, or if the maximum drawdown isn't smaller than 1/N's. The deflated Sharpe ratio below the harness's level also refutes it as a candidate. Costs that take more than a third of the Sharpe ratio before costs (Carver's limit) would mean that the weekly check trades too often for its edge.

## The result

RESULT_PENDING
