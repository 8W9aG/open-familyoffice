# Bitcoin while attention runs high

Draw `draw-1202112326`: an explore draw for a monthly strategy in the crypto market. This thesis was written before any test.

## In brief

- **Claim:** Abnormally high attention to bitcoin comes before high returns, so timing bitcoin by attention beats holding it.
- **Rule:** At the start of each month, hold BTC-USD while the Bitcoin article's Wikipedia views over 30 days run above their mean over a year, else bills.
- **Result:** Sharpe +1.02 against BTC-USD's +0.95 from 2016 to 2026, with a drawdown of 64% against 83%; candidate.

## The claim

When attention to bitcoin is abnormally high, its returns over the next weeks tend to be high. So at the start of each month, hold BTC-USD while the views of Wikipedia's Bitcoin article over the last 30 days run above their mean over the last year, and bills otherwise. The book earns a higher Sharpe ratio than holding BTC-USD throughout.

## The mechanism

New buyers come to bitcoin when they hear about it, and attention leads their buying. Rising attention brings a wave of new investors whose demand pushes the price up over the following weeks. Falling attention means fewer new buyers, and the price drifts. The ones who lose to the rule are the holders who stay in through the quiet spells, when the price lacks new demand.

## The sources

- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies* 34(6), 2689–2727. NBER working paper w24877. #1158 holds its review. Only its abstract and summaries were read: proxies for investor attention strongly forecast future cryptocurrency returns, and when crypto-specific attention is abnormally high, returns tend to rise. The summaries don't confirm which attention proxies the paper uses, so Wikipedia page views stand in for them here.
- The `wikipedia-pageviews` dataset (#964): daily views of English Wikipedia's Bitcoin article, from 2015-07-01, each day known a day after it ends. It is registered as an untradable ticker, `BTC-WIKI-VIEWS`, in this PR, so a rule can read it.

## The exact rule

- Ticker: BTC-USD.
- Horizon: monthly.
- Signal: hold while `mean(series(wikipedia-pageviews.Bitcoin, views), recent) > mean(series(wikipedia-pageviews.Bitcoin, views), year)`, with `recent: 30` and `year: 365` daily values.
- Sizing: the whole book in BTC-USD while the signal holds, else bills.
- Benchmark: the default, BTC-USD bought and held.

The windows are this thesis's choice, a month against a year, not tuned. The views start in mid-2015, so the rule trades from mid-2016.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above BTC-USD's, by stepping out of the long quiet declines, such as 2018 and 2022.

Refuted if the net Sharpe ratio is at or below BTC-USD's, or the deflated Sharpe ratio is below the harness's level. Attention also peaks at bubble tops, so the rule may buy the peaks, which would refute it.

## The result

The test: `scripts/backtest.py bitcoin-attention`, on Yahoo's daily BTC-USD from 2014-09-18 to 2026-12-02 (4,459 periods), with the page views as known a day after each day, idle cash at the three-month bill rate and UK tax. The first trade is on 2016-07-02, once a year of views exists.

**Verdict label: candidate.** The deflated Sharpe ratio is 1.000 against the level 0.95, over 1 trial. StepM rejects a zero alpha at a family-wise error of 10%. The mean excess over BTC-USD after costs and tax is −0.000633 a period, so it isn't a paper trade.

| Metric | Strategy, net | BTC-USD bought and held |
| --- | --- | --- |
| A year | +40.4% | +49.0% |
| Volatility | 41.3% | 65.8% |
| Sharpe ratio | +1.03 | +0.94 |
| Max drawdown | −64.3% | −83.4% |

The book held BTC-USD 27.9% of the time. Costs came to 2.95 times the starting capital, as a sum in currency on a book that grew more than 60-fold, and took 36% of the Sharpe ratio before costs, just over the limit of a third.

**The thesis held.** It named a net Sharpe ratio at or below BTC-USD's, or a DSR under the level, as refutations, and neither applies. Holding bitcoin a little over a quarter of the time, when attention ran above its yearly mean, earned most of its return with less volatility and a much smaller drawdown.

**It held after the paper, too.** On raw daily returns, without bills:

| Span | Rule's Sharpe ratio | BTC-USD's Sharpe ratio |
| --- | --- | --- |
| 2016-07 to 2020 | 1.37 | 1.48 |
| 2021 to 2026, after the paper | 0.86 | 0.50 |

Before 2021 the rule trailed bitcoin slightly. From 2021, when the paper was published, it beat it clearly. A likely part of that, not measured here, is that attention fell through the 2022 decline, so the rule was out of the market for most of it.

## What it did without

- **The paper's own attention proxy.** Wikipedia page views stand in for it (#1158 will say which proxies the paper uses).
- **A crypto cost model and quoted spreads.** BTC-USD's spread is range-estimated (#1175).
- **ETH-USD and other coins.** Only bitcoin's article is read.

## Literature issues opened

None new. #1158 holds the review of Liu and Tsyvinski (2021).

**2026-12-03 (#1701):** BTC-USD now takes their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. The Sharpe ratio went from +1.01 to +1.00. The verdict doesn't change: candidate.
