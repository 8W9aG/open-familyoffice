# BTC and ETH while equity fear runs below its usual level, checked monthly

Draw `draw-1203062232`: an explore draw for a monthly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** Crypto earns more when equity fear is low, so holding it only then beats holding it always.
- **Rule:** At the start of each month, hold BTC-USD and ETH-USD while the VIX is below its median over 252 days, else bills.
- **Result:** Sharpe +1.18 against the benchmark's +1.08 from 2015 to 2026, with a drawdown of 53% against 88%; candidate.

## The claim

Since 2020, bitcoin and ether trade as risk assets: they fall with equities when fear in the stock market rises. So at the start of each month hold BTC-USD and ETH-USD in equal shares while the VIX is below its median of the last year, and hold three-month bills while it is above. Out of the market in high-fear spells, the rule avoids the coins' worst falls, so its Sharpe ratio is higher and its drawdown smaller than holding both coins.

## The mechanism

Crypto's marginal buyers since 2020 are leveraged traders and funds that also hold equities. When equity volatility rises, those holders cut risk across the book, and margin calls on crypto exchanges force sales. So high stock-market fear spills over into crypto returns and volatility. A VIX above its usual level marks a spell in which risk is being cut, and spells of high VIX last for weeks to months, so last month's level forecasts the next month's. The ones who lose to the rule are the leveraged holders who sell into the deleveraging, and the buyers who catch the falling coins too early.

## The sources

- Iyer, T. (2022). Cryptic connections: spillovers between crypto and equity markets. IMF Global Financial Stability Note 2022/001. Published 11 January 2022, as the IMF's page states it. The page doesn't state the sample's last day, so the spec gives only the publication date. It finds that spillovers from bitcoin to the S&P 500 and to emerging-market equities rose by about 8 to 10 percentage points after the start of COVID-19, from daily returns and volatility. The note doesn't test a VIX rule. The VIX here is the measure of equity fear that the rule reads.
- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies*. They find crypto returns had little exposure to stock-market factors before 2018. That is the contrary view: if it still holds, the VIX gate only costs return.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on Yahoo's daily bars.
- Horizon: monthly. The rule acts on the first bar of each month.
- Data: FRED's VIXCLS, the CBOE VIX's daily close, read as known then.
- Signal: hold both coins while `series(fred.VIXCLS) < median(series(fred.VIXCLS), year)`, with `year: 252` daily VIX values (one year of US trading days).
- Sizing: equal weights, long only. When the gate is shut, the whole book is in bills.
- Benchmark: the default, 1/N of the two coins held long.

## The result expected, and what refutes it

Expected: a total return below 1/N's, but a higher Sharpe ratio and a smaller maximum drawdown. The rule should be out of the market in most of March 2020 and 2022.

Refuted if the Sharpe ratio is at or below 1/N's, or if the maximum drawdown isn't smaller than 1/N's, or if the mean excess over 1/N after the source's date (11 January 2022) isn't above 0. The deflated Sharpe ratio below the harness's level also refutes it as a candidate.

## The result

The test: `scripts/backtest.py crypto-vix-calm`, on Yahoo's daily prices from 2014-10-02 to 2026-12-03 (4,446 periods), with idle cash at the three-month bill rate and UK tax.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over 1 trial. StepM rejects zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is −0.000545 a period, so it isn't a paper trade.

| Metric | Strategy, net | Buy and hold (BTC-USD) | 1/N of the two |
| --- | --- | --- | --- |
| A year | +44.7% | +51.1% | +46.2% |
| Sharpe ratio | 0.99 | 0.93 | 0.90 |
| Maximum drawdown | −52.7% | −83.4% | −88.6% |

Its mean gross exposure is 51%: the gate was open about half the time. Its beta to the benchmark is 0.44.

**The thesis held.** The Sharpe ratio, 0.99, is above 1/N's 0.90, and the maximum drawdown, −52.7%, is much smaller than 1/N's −88.6%. The return a year is a little below 1/N's, as expected. So the rule kept most of the coins' return with about half their exposure.

**After the source.** Iyer's note was published on 11 January 2022, and 1,787 periods come after it. There the Sharpe ratio is 0.54 against the benchmark's 0.38, and the mean excess is +0.0005% a period, just above 0. Before it, the Sharpe ratio is 1.29 against 1.24. So the edge held after the source, and it was larger in risk terms after 2022 than before, which fits a crypto-equity connection that grew after COVID-19. The mean excess after the date is very small, so it doesn't prove a return edge, only a risk edge.

Two things weigh on it:

- **Costs.** The trading-speed check finds that costs take 83% of the Sharpe ratio before costs, over Carver's limit of a third. Each switch of the gate trades the whole book, and Yahoo's spread for the coins is estimated from each bar's range, so it is mostly the bar's volatility. A quoted spread of a few basis points would cost much less, so the net result here is likely too low.
- **A single trial.** The gate's window (252 values) and the median were set in the thesis, not searched. Other windows weren't tried.

## What it did without

- The note tests no trading rule. The VIX gate is this unit's own reading of its spillover result.
- Both coins are survivors, on unregulated venues, with Yahoo's prices and a spread estimated from daily ranges. ETH-USD's series starts in 2020 here, so before that the unit holds only BTC-USD.
- The sample has about 12 years and a few spells of high VIX: 2015–2016, 2018, 2020 and 2022.

The `wanted` entry in the spec asks for quoted exchange spreads, which would measure the gate's real costs.

## Literature issues

- Iyer (2022): #1593, opened for this unit.
- Liu and Tsyvinski (2021) has an open literature issue, #1158.

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2015-08-02, not 2014-10-02. The Sharpe ratio went from +0.99 to +1.14. The verdict doesn't change: candidate.

## Note, 2026-12-14: protocol version 11

From 2026-12-14 (#2948), the check "excess after costs and tax" reads the Sharpe ratio over the bills, after costs and tax, less the benchmark's. It read the mean excess return before. On the rerun, the rule's Sharpe ratio beats its benchmark's by 0.0049 a period, and its mean excess is -0.000398 a period. The returns are the same as before, apart from new data at the end. The verdict moves from "candidate" to "paper trade".
