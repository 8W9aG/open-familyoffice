## In brief

- **Claim:** Bitcoin and ether each trend over a month, so holding each coin only after a month in which it rose beats holding both all the time.
- **Rule:** At the start of each month, each of BTC-USD and ETH-USD has half of the book while its 30-day return is above zero, and that half is in bills otherwise.
- **Result:** Sharpe +1.03 against 1/N's +1.01 from 2015 to 2026, with a drawdown of 59% against 89%; candidate.

## The claim

Each of bitcoin and ether trends over one month. A coin that rose over the last 30 days tends to keep rising in the next month, and a coin that fell tends not to recover in it. So a book that holds each coin for the month only while its last 30-day return is above zero, and holds bills for that coin's half otherwise, earns a higher Sharpe ratio than holding both coins all the time, with a smaller drawdown.

## The mechanism

Liu, Tsyvinski and Wu find that crypto momentum is a priced factor at horizons of one to four weeks, and that it is strongest in the larger coins. The explanation is investor attention and slow reaction: news and flows reach coin prices over weeks, and buyers chase a coin that is rising. The ones who lose are the holders who buy into a coin that has fallen and expect it to recover within the month, and the sellers who leave a rising coin too early.

The rule is long or out, never short, so it also works as a filter for crash months. Crypto's worst drawdowns (2018, 2022) were long declines, and a rule that is out of a coin after a down month misses part of each.

## The sources

- Liu, Tsyvinski and Wu, "Common risk factors in cryptocurrency" (2022), reviewed in `docs/literature/crypto-risk-factors.md`. The review reads the NBER working paper w25882 of May 2019. Its sample runs from 2014 to 2018, and it states no exact last day, so the sample end here is the year 2018. The publication date is the working paper's year, 2019. The three-week strategy, top fifth minus bottom fifth, earns 4.1% a week before costs (t = 2.74), and 4.2% a week among the coins above the median size. The paper ranks a cross-section of coins. Two coins can't be ranked into fifths, so this rule judges each coin on its own past return: time-series momentum, not cross-sectional.
- The related trials on these two coins, all seen before this thesis was written: `crypto-momentum` (7-day lookback, weekly), `crypto-momentum-90d` and `crypto-momentum-180d` (weekly), `crypto-faber-10m` (10-month mean, monthly) and `eth-btc-rotation-monthly` (the pair ranked on 30 days, monthly, rejected against 1/N). This unit is a new rule, not a revision of any of them. It is the only one with a one-month lookback that is checked monthly and judges each coin on its own.

## The exact rule

- Tickers: BTC-USD and ETH-USD, Coinbase Exchange's daily bars (#1701). Coins trade every day.
- Score: the coin's price. Filter: the coin's return over the last `lookback: 30` daily bars is above zero. That is about one month, the long end of the paper's one-to-four-week range.
- Sizing: `side: long`, `weights: equal`, `cap: half`. Each coin that passes the filter has half of the book. The half of a coin that fails is in three-month bills.
- Horizon: monthly. The rule acts at the start of each month.
- Benchmark: 1/N of the two coins.
- Costs: the harness's cost model for the coins.

## The result expected, and what refutes it

Expected: a Sharpe ratio after costs above 1/N's, and a maximum drawdown well below 1/N's, because the rule is out of a coin in months after it fell.

Refuted if the Sharpe ratio after costs is at or below 1/N's, or if the deflated Sharpe ratio is below the harness's level. Almost the whole backtest is after the source's sample end of 2018, so the `after the source` check covers most of it. If the edge holds before 2019 but not after it, the thesis fails out of sample.

## The result

The test: `scripts/backtest.py crypto-momentum-30d`, on Coinbase Exchange's daily prices from 2015-09-02 to 2026-12-03 (4,111 periods), with idle cash at the three-month bill rate and UK tax. Before ETH-USD's series starts in May 2016, only BTC-USD can pass the filter.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over 1 trial, and StepM rejects zero alpha at a family-wise error of 10%. The mean excess over the benchmark after costs and tax is −0.000507 a period, so it isn't a paper trade. The label says only that the return isn't noise. It doesn't say that the rule beats holding both coins.

| Metric | Strategy, net | Buy and hold (BTC-USD) | 1/N of the two |
| --- | --- | --- | --- |
| A year | +53.2% | +62.0% | +60.0% |
| Sharpe ratio | 1.03 | 1.03 | 1.01 |
| Maximum drawdown | −59.3% | −83.8% | −88.7% |

It is in the market 63% of the time, with a mean gross exposure of 0.52 and a beta of 0.54 to the benchmark. Its turnover is 0.016 of the book a day, about six times the book a year.

**The thesis held over the whole sample, but only just, and not after the source.** The Sharpe ratio, 1.03, is above 1/N's 1.01, so the first refutation test doesn't apply, and the drawdown is 30 points smaller, as expected. But the margin in Sharpe ratio is 0.02, and the return a year is 7 points below 1/N's. The rule mostly buys a smaller drawdown with a smaller return, at about the same return for each unit of risk.

**After the source.** The source's sample ends in 2018. In the 1,217 periods up to then, the Sharpe ratio is 1.83 against the benchmark's 1.47. In the 2,894 periods after it, the Sharpe ratio is 0.68 against 0.86, and the mean excess is −0.056% a period. The thesis named this case as a refutation: the edge holds before 2019, but not after it. So the thesis fails out of sample. Over the whole sample, the rule's lead over 1/N comes from the 2015 to 2018 years, which include the 2018 crash, when a rule that is out after a down month gains most.

Three things weigh on it:

- **Costs.** The harness's trading-speed check finds that costs take 92% of the Sharpe ratio before costs, over Carver's limit of a third. Each switch moves half of the book between a coin and bills.
- **Two survivors.** The paper ranks a cross-section of coins. Here each of two survivors is judged only against zero, so the test is of time-series momentum, which the paper doesn't test.
- **Whipsaws.** A one-month signal is late both out of a decline and back into a rise, and each late switch costs the move that it misses.

## What it had to do without

- Quoted spreads. The harness's cost model sets the coins' spreads, and it isn't a record of quoted spreads.
- A cross-section. Coinbase Exchange keeps its dead coins (#663), so a cross-sectional test across its products, ranked into fifths as the paper does, is possible, but it needs each product registered as a ticker.

## Literature

The only source, Liu, Tsyvinski and Wu (2022), is reviewed in `docs/literature/crypto-risk-factors.md`. No new source was read, so no literature issue was opened.
