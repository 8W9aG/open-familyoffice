# BTC and ETH while the Federal Reserve's Treasury holdings grow, checked weekly

Draw `draw-1208192916`: explore, for a weekly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** Bitcoin and ether earn their return for risk mostly while the Federal Reserve adds to its Treasury holdings.
- **Rule:** At the start of each week, hold BTC-USD and ETH-USD in equal shares while the Fed's Treasury holdings are above their level 13 weeks earlier, else bills.
- **Result:** Sharpe +0.78 against 1/N's +0.93 from 2015 to 2026, with a drawdown of 86% against 89%; candidate.

## The claim

Bitcoin and ether earn their return for risk mostly while the Federal Reserve adds to its holdings of Treasury securities, and little while it lets them run off. At the start of each ISO week, hold BTC-USD and ETH-USD in equal shares while the holdings are larger than 13 weekly values earlier, and three-month bills otherwise. Its Sharpe ratio is then higher than 1/N's, and its drawdown smaller.

## The mechanism

When the Fed buys Treasuries, it pays with new reserves and takes duration out of the market. Investors who sold the bonds move to riskier assets, and leveraged traders fund their positions more easily. When the holdings run off, the public must fund the Treasury in place of the Fed, and risk appetite falls. Crypto has no cash flows to anchor its price and depends on that appetite. Purchase and runoff programmes last for months or years, so a weekly check of a slow series can follow them and seldom trades. That matters here, because a taker's fee on Coinbase is large. The losers are the holders who keep a full position through a tightening and sell late.

The case against it is also strong. The programmes are announced before they start, so a price that looks ahead has moved by the time the holdings do. And purchases of bills to keep reserves ample, as from October 2019, add to the holdings with no change in the stance of policy.

## The sources

- Che, N., Copestake, A., Furceri, D. and Terracciano, T. (2023). The crypto cycle and US monetary policy. *IMF Working Paper* WP/23/163, published on 4 August 2023. One factor explains about 80% of the variance of crypto prices, and "US Fed tightening reduces the crypto factor through the risk-taking channel". It measures policy with the shadow federal funds rate, to take in balance sheet policy. I read the IMF's abstract page and the authors' summary on Duke's FinReg Blog. The paper's PDF refused the request, so its sample end isn't known here and the spec gives only the publication date. The paper doesn't test this rule.
- Karau, S. (2021). Monetary policy and Bitcoin. *Deutsche Bundesbank Discussion Paper* 41/2021 (#1735). The contrary view: a Fed tightening raises bitcoin's price.
- `tlt-fed-purchase-flow` reads the same series for long Treasuries, over 4 weeks and with a 1% threshold. `crypto-m2-liquidity` and `crypto-m2-liquidity-3m` gate the coins on the money stock. M2 also moves with bank lending and fiscal payments, so it isn't the Fed's own action.

## The exact rule

- Tickers: BTC-USD and ETH-USD, on daily bars from Coinbase.
- Horizon: weekly. The rule acts on the first bar of each ISO week.
- Data: FRED's `TREAST`, the Wednesday level of the Fed's Treasury holdings in the H.4.1 release, as known then through ALFRED's vintages.
- Signal: hold both coins while `return(series(fred.TREAST), weeks) > $zero`, with `weeks: 13`, one quarter, and `zero: 0`.
- Sizing: equal weights, long only. When the gate is shut, the whole book is in bills.
- Benchmark: the default, 1/N of the two coins held long.

The quarter's window and the zero threshold are fixed here, with no search. The broad dates of the Fed's programmes and of the coins' bull and bear markets are public knowledge, and I knew them when I wrote this. So the thesis isn't free of hindsight, and only the span after the source's publication is close to a fair test.

## The result expected, and what refutes it

Expected: a Sharpe ratio above 1/N's, a smaller maximum drawdown, about half of the time in the market, and few switches. The gate should be shut through most of 2018 and from the second half of 2022, and open from late 2019 to early 2022.

Refuted if the Sharpe ratio is at or below 1/N's, or if the maximum drawdown isn't smaller than 1/N's. A mean excess over the benchmark at or below 0 after the source's publication also counts against it: the long runoff after 2022 is where a rule that mistakes the past for a cause would miss the recovery.

## The result

The test: `scripts/backtest.py crypto-fed-holdings-growth`, on daily prices from 2015-07-28 to 2026-12-07 (4,151 periods), with idle cash at the three-month bill rate and UK tax. ETH-USD joins when it lists. It was run once, with the rule and the parameters of the thesis.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.995 against the level 0.95, over 1 trial. It is not a "paper trade": StepM doesn't reject zero alpha at a family-wise error of 10%, and the mean excess over the benchmark after costs and tax is −0.000718 a period. The label says that the return over bills is unlikely to be luck, which is true of nearly any rule that held these coins for half of the time. It doesn't say that the gate helps.

| Metric | Strategy, net | Buy and hold (BTC-USD) | 1/N of the two |
| --- | --- | --- | --- |
| A year | +34.2% | +56.3% | +54.3% |
| Volatility | 54.1% | 66.6% | |
| Sharpe ratio | +0.78 | +0.97 | +0.93 |
| Max drawdown | −86.4% | −83.8% | −88.7% |

- Costs: 6% of the Sharpe ratio before costs. Turnover: 0.5% of the book a period. The gate trades seldom, as expected.
- Mean gross exposure and time in market: 47%.
- Beta: 0.52 to the benchmark, 0.65 to the market; 0.79 to the market when it falls and 0.50 when it rises.
- Factors: the alpha after the Fama–French five factors and momentum is +40% a year (standard error 16%), over 2,811 periods. The factors explain 6% of its variance. This is the return of the coins, not of the gate.
- Crisis windows: it covers the Covid crash, but not LTCM and Russia, nor the financial crisis.

**After the source: the edge did not hold.** In the 1,221 periods after 4 August 2023 the Sharpe ratio is −0.46 against the benchmark's +0.55, and the mean excess is −0.108% a period. Before it, the Sharpe ratio is +1.11 against +1.15, so the rule was behind there too.

The spells below come from the recorded daily returns, on the days when the strategy's return differs from bills'. The years' returns are the strategy's, net, and BTC-USD's.

| Spell | Gate | What it did |
| --- | --- | --- |
| November 2017 to October 2019 | shut | avoided 2018 (+2.0% against −73.4%), but missed the end of 2017 and most of 2019 (−20.9% against +94.1%) |
| October 2019 to July 2022 | open | +387.3% against +304.6% in 2020 and +187.3% against +59.4% in 2021, from ether's half of the book, then most of the fall of 2022 (−64.3% against −64.2%) |
| July 2022 to December 2025 | shut | missed 2023 (+5.3% against +155.8%) and 2024 (+5.2% against +120.8%) |
| December 2025 to December 2026 | open | took the fall of 2026 (−48.7% against −45.8%) |

**The thesis didn't hold.** The Sharpe ratio is below 1/N's, which the thesis named as a refutation. The drawdown is smaller than 1/N's by only 2 points and larger than bitcoin's. The case against the rule, as the thesis gave it, fits what happened. The holdings turn after the market does: they still grew, over 13 weeks, through the first half of 2022, when the fall was nearly over before the gate shut. They then ran off for more than three years, through the whole recovery. And the gate opened again in December 2025 for a year in which the coins halved. Two cycles of the Fed's holdings are too few to say that the sign is the opposite.

A shorter window would not mend this. It would shut the gate some weeks earlier in 2022, but leave it shut in 2023 and 2024, which cost the most.

## What it had to do without

- **The source's measure of policy.** The paper uses a shadow rate, which moves when a programme is expected. The holdings move only when it is carried out. The spec records the shadow rate under `wanted`.
- **The source's sample end.** Only the publication date is known here, so the split is later than it should be.
- **Estimated costs.** The coins' spread is estimated from each bar's range (#1175).
- **Survivors.** BTC and ETH are the two coins that lasted.

The literature issue opened: #2256, for Che, Copestake, Furceri and Terracciano (2023). #1735 already covers Karau (2021).
