# BTC and ETH while US small caps beat large caps over six months, checked monthly

Draw `draw-1214101714`: an explore draw for a monthly strategy in the crypto market. The draw suggested the `french-library` dataset among the signals that no strategy reads yet. This unit reads it. This thesis was written before any test.

## In brief

- **Claim:** BTC and ETH earn more per unit of risk while US small caps have beaten large caps over six months.
- **Rule:** Each month, hold BTC-USD and ETH-USD in equal shares while the French SMB factor's last 126 daily returns sum above zero, else bills.
- **Result:** Sharpe +0.81 against 1/N's +0.99 from 2015 to 2026, with a drawdown of 82% against 89%; candidate.

## The claim

A US small-cap lead over large caps marks a spell of high appetite for speculative, hard-to-value assets. Crypto is the most speculative of these. So BTC-USD and ETH-USD, held only while the Fama–French size factor (SMB) summed over its last 126 daily returns is above zero, earn a higher Sharpe ratio and a smaller drawdown than 1/N of the two coins held all the time.

## The mechanism

Baker and Wurgler (2006, `docs/literature/baker-wurgler-investor-sentiment.md`) show that small, young, volatile and unprofitable stocks move most with market-wide investor sentiment. Those stocks are hard to value and costly to arbitrage, so the demand of speculators sets their prices more than in large stocks. Crypto has no cash flows at all, so it is harder to value than any of those stocks, and retail and leveraged holders hold a large part of it. When small caps beat large caps for six months, speculative demand and the funding for it are probably high, and the claim is that this demand continues to lift crypto in the next month. When large caps lead, holders move to safe, large assets, and crypto falls with the small speculative stocks. The holders that lose to the rule are those that keep crypto through a turn of appetite to safety, and those that sell it while appetite returns.

The sign is not the one that Baker and Wurgler test. They find that a high *level* of sentiment predicts *low* later returns of speculative stocks: a contrarian result over one to a few years. This rule reads a six-month *change* in the relative price of small stocks, and it follows that change for one month. So the paper supports the link between speculative assets and sentiment, but not the direction of this rule. If the result is negative, the contrarian reading of the paper is the first alternative, and it counts as a new trial in this family.

## The sources

- Baker, M. and Wurgler, J. (2006). Investor sentiment and the cross-section of stock returns. *The Journal of Finance* 61(4), 1645–1680. Its sample ends in 2001, and it was published in August 2006. The rule applies its idea to an asset that did not exist in 2006, so the whole crypto sample is after the source. The spec's `source` gives `sample_end: 2001-12-31` and `published: 2006-08-01`. The paper gives its sample by year only, so the last day of 2001 is the end of that year, and the first day of August 2006 is the start of the issue's month.
- Liu, Tsyvinski and Wu (2022), `docs/literature/crypto-risk-factors.md`. They find that the US stock factors, SMB with them, do not explain crypto returns in 2014 to 2018. That is the main evidence against this thesis. It is about the same week's returns, not about a lagged six-month signal.

## What the dependency graph says

No ticker report exists for BTC-USD or ETH-USD in `docs/tickers/`, and the graph's members (`registry/graphs/all.json`) do not include the French factors. So the thesis uses no graph edge, and the spec names no `edges`.

## The exact rule

- Tickers: BTC-USD and ETH-USD, from Coinbase Exchange's daily bars.
- Horizon: monthly. The rule acts on the first bar of each month.
- Signal: `french-library` symbol `ff3.SMB`, the daily return of the size factor as a fraction. The harness makes each value visible 70 days after its day (`fetchers.BACKFILL`), because the library publishes its files about two months late. So the signal at a bar is the sum of the last 126 daily SMB returns that were public then, about six months of trading days that end about ten weeks before the bar.
- Gate: `sum(series(french-library.ff3.SMB), window) > $zero`, with `window: 126` and `zero: 0`. No other window is tried.
- Sizing: equal weights, long only. With the gate open each coin holds half the book. With the gate closed the book is in three-month bills.
- Benchmark: 1/N of the two coins, the harness's default.

## The result expected, and what refutes it

Expected: a Sharpe ratio above 1/N's over the whole run, with a smaller largest drawdown, because the gate should be closed in much of 2018 and 2022, when large caps led and crypto fell.

Refuted: a Sharpe ratio at or below 1/N's, or a mean excess return over 1/N below zero with no drawdown gain. A gate that is closed in most months, so that the run is mostly bills, also refutes the claim as a useful rule, whatever its Sharpe ratio.

## The test

`uv run python scripts/backtest.py crypto-small-caps-lead`, one trial, on Coinbase Exchange's daily bars of BTC-USD from 2015-08-02 and ETH-USD from its listing, to 2026-12-13 (4,152 days). The SMB factor is a new untradable ticker, `registry/tickers/FF-SMB.yaml`, so that the spec may read it. Its series was already on the Volume. The record is `backtests/crypto-small-caps-lead.json`.

## The result

The harness labels it **candidate**. Its deflated Sharpe ratio is 0.997 over one trial. But its Sharpe ratio after costs and tax does not beat the benchmark's, and StepM does not reject a zero alpha.

| | The rule, net | 1/N of the two coins | BTC-USD bought and held |
| --- | --- | --- | --- |
| Return a year | +31.7% | +56.3% | +65.8% |
| Sharpe ratio | +0.80 | +1.01 | +1.09 |
| Largest drawdown | −81.7% | −88.7% | −87.6% |

The gate was open 38% of the time. Its mean excess over 1/N is −0.107% a day. Inside the market its return is the benchmark's to within noise: +0.281% a day against +0.294%. An equal exposure at random times does as well as the gate does 34% of the time (the exposure null p-value is 0.34). So the gate chooses its months no better than chance, and it only lowers the exposure.

The rule lost 70% in 2018, so the gate was open for most of crypto's fall from its peak. In 2022 the gate was closed in more months, and the rule lost 12%. The drawdown is 7 points smaller than 1/N's, which is about what 38% exposure gives with no timing at all.

**The thesis did not hold.** The Sharpe ratio is below 1/N's, and the mean excess is below zero with only a small drawdown gain. That is the refutation that the thesis set. Every day of the run is after the source's sample end (2001-12-31). So the "after the source" check reads the whole run: Sharpe +0.85 against the benchmark's +1.12 on its own scale, mean excess −0.105% a day. This agrees with Liu, Tsyvinski and Wu (2022): the US size factor tells nothing about crypto here.

## What it did without

- **A late signal.** The French library publishes about two months late, so the rule reads a size factor that ends about ten weeks before each trade. A daily signal of the same idea, such as the ratio of IWM to SPY from Yahoo Finance, has no delay. It is a different rule and would be a new trial in this family.
- **A sentiment index.** SMB is only a proxy for speculative appetite. Baker and Wurgler's own index is the direct measure, and it is not registered (`wanted` below).
- **Two survivors.** BTC-USD and ETH-USD are the two largest coins and have not failed. A rule on many coins, dead ones too, would test the idea on the speculative coins where it should be strongest.

## Literature

The thesis cites Baker and Wurgler (2006) and Liu, Tsyvinski and Wu (2022), which `docs/literature/baker-wurgler-investor-sentiment.md` and `docs/literature/crypto-risk-factors.md` cover. So no literature issue was opened. This unattended run did not search the web.
