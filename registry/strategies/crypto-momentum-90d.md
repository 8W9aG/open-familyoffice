# Crypto 90-day time-series momentum on BTC and ETH, rebalanced weekly

Draw `draw-1202014129`: a revision draw for a weekly strategy in the crypto market, revising `crypto-momentum`. This thesis is committed before any test.

## In brief

- **Claim:** A coin that rose over the last 90 days keeps rising, so a longer momentum rule beats the 7-day rule of `crypto-momentum`.
- **Rule:** At the start of each ISO week, hold each of BTC-USD and ETH-USD while its 90-day return is above zero, else bills.
- **Result:** Sharpe +0.73 against the benchmark's +1.08 from 2015 to 2026, with a drawdown of 88% against 88%; rejected.

## The claim

At the start of each ISO week, hold `BTC-USD` and `ETH-USD` in equal shares whenever the coin's trailing 90-day (~3-month, 13-week) return is above zero, and hold three-month Treasury bills (`DTB3`) otherwise. Keep the exact same rule tree, tickers, weekly rebalance schedule, and `1/N` benchmark as `crypto-momentum`, changing only `lookback` from 7 days to 90 days (a clean single-parameter second trial in the same rule family).

This directly addresses the primary failure diagnosed in `crypto-momentum` (`candidate`, +16.8%/yr net vs +49.4%/yr `1/N`, Sharpe +0.56 vs +0.94, max drawdown −86.3% vs −83.4%): **turnover and trading costs destroyed the strategy.** With `lookback: 7`, `crypto-momentum` turned over 8.69% of the book every day, paid **1,703% of capital** in cumulative trading costs, and surrendered **82% of its gross Sharpe ratio** to costs (well over Carver's 33% limit). Lengthening the lookback from 1 week to 90 calendar days (~1 quarter) cuts signal whipsaws and turnover roughly five- to eight-fold while retaining weekly exit responsiveness when a major crypto bear market begins.

## The mechanism

Liu and Tsyvinski (2021) and Liu, Tsyvinski and Wu (2022) document strong time-series and cross-sectional return continuation in major cryptocurrencies, driven by retail investor attention waves, slow institutional adoption cycles, and leveraged momentum flows that amplify both multi-month bull runs and prolonged crypto winters (2018, 2022). However, because cryptocurrency bid-ask spreads and intraday volatility (captured by the harness's Abdi–Ranaldo daily CHL spread estimator) are much wider than in US equities, short 1-week lookbacks (`crypto-momentum`, 82% of gross Sharpe lost to costs) and daily 20-day moving averages (`crypto-trend-ma`, 94% of gross Sharpe lost to costs) churn capital faster than the signal can pay for itself.

Evaluating a 90-day trend signal once a week separates genuine multi-month bull/bear regimes from weekly noise: the strategy should stay invested through most of multi-month rallies with minimal turnover, step into three-month Treasury bills during prolonged 50%–80% crypto drawdowns, and bring trading costs well below Carver's one-third limit.

## The sources

- Liu, Y. and Tsyvinski, A. (2021). Risks and returns of cryptocurrency. *The Review of Financial Studies* 34(6), 2689–2727. Only its abstract and summary findings on cryptocurrency time-series momentum and investor attention were read here; a literature issue will be opened for a full review.
- Liu, Y., Tsyvinski, A. and Wu, X. (2022). Common risk factors in cryptocurrency. *Journal of Finance* 77(2), 1133–1177 (reviewed in `docs/literature/crypto-risk-factors.md`).
- Carver, R. (2015). *Systematic Trading* (reviewed in `docs/literature/systematic-trading-carver.md`), for the rule that trading costs should take less than a third of gross Sharpe ratio.
- `registry/strategies/crypto-momentum.yaml` (`backtests/crypto-momentum.json`), whose 7-day lookback lost 82% of gross Sharpe to costs.

## The exact rule

- Tickers: `BTC-USD` and `ETH-USD`, from Yahoo Finance.
- Horizon: `weekly` (rebalanced at the start of each ISO week).
- Parameters: `lookback: 90`, `zero: 0` (same parameter names and rule tree as `crypto-momentum`, so `spec.family(rule)` is identical).
- Signal (`score`): `price`.
- Condition (`when`): `gt(return(price, lookback), value(zero))`.
- Sizing: `weights: equal`, `side: long` (50% each when both coins have positive 90-day return; 100% in the single qualifying coin when only one qualifies; 100% three-month Treasury bills when neither qualifies).
- Benchmark: the default, `1/N` of `BTC-USD` and `ETH-USD` bought and held.

## The result expected, and what refutes it

Expected: a sharp drop in turnover and trading costs relative to `crypto-momentum` (costs falling from 82% of gross Sharpe to under Carver's 33% threshold), a higher net annualized return and net Sharpe ratio than `crypto-momentum` (+16.8%/yr, Sharpe +0.56), and a shallower maximum drawdown than `1/N` buy-and-hold (−83.4%). Because `BTC-USD` and `ETH-USD` are survivor coins that compounded at +49.4%/yr, beating `1/N` on raw mean return while sitting in cash during bear phases remains a high bar (so StepM / mean excess return over `1/N` may still fail even if risk-adjusted Sharpe improves substantially).

Refuted if trading costs still take more than a third of gross Sharpe ratio, if net Sharpe ratio fails to improve over `crypto-momentum`'s +0.56 or lags `1/N`'s +0.94, if gross weekly returns on positive-90d coin-weeks do not beat negative-90d coin-weeks, or if the deflated Sharpe ratio fails the harness's 0.95 level.

## The result

The test: `scripts/backtest.py crypto-momentum-90d`, on Yahoo Finance daily `BTC-USD` and `ETH-USD` bars from 2014-09-18 to 2026-12-02 (4,458 periods, 623 weekly rebalances after the 90-day warm-up), in the exact same rule family (`spec.family`) as `crypto-momentum`. Idle cash earns FRED's three-month bill rate (`DTB3`). Fills pay IBKR US stock costs (with Abdi–Ranaldo daily CHL spread estimates). The returns are before UK tax.

**Verdict label: candidate.** Look-ahead oracle, deflated Sharpe ratio (**DSR 0.993** against 0.95, over 1 trial), position (mean gross exposure 62.18%), and UK tax all passed. **StepM failed** (does not reject zero alpha at a 10% family-wise error rate), and **excess after costs and tax failed** (−0.002183 a period against `1/N` buy-and-hold; −0.002183 against market competitor `BTC-USD`).

| Metric | Strategy, net (`lookback: 90`) | Original `crypto-momentum` (`lookback: 7`) | Buy and hold (`1/N`) |
| --- | --- | --- | --- |
| Total | +1,751.1% | +566.9% | +12,959.2% |
| A year | +27.0% | +16.8% | +49.1% |
| Volatility | 58.0% | 54.9% | 65.8% |
| Sharpe ratio | +0.71 | +0.56 | +0.94 |
| Max drawdown | −80.6% | −86.3% | −83.4% |

Lengthening `lookback` from 7 to 90 days cut daily turnover almost fourfold (8.69% → **2.23%**) and lifted annualized net return by +10.2 percentage points (+16.8%/yr → **+27.0%/yr**) and net Sharpe from +0.56 to **+0.71**, while trimming max drawdown from −86.3% to −80.6%. However, `trading speed` still failed Carver's threshold: cumulative costs reached **1,020.1% of capital** over 12.2 years (down from 1,703.3% in `crypto-momentum`), still taking **67%** of the Sharpe ratio before costs.

**The signal before costs.** Splitting the 623 weekly rebalances into positive-90d versus negative-90d coin-weeks shows both why the trend signal has directional content and why it still trails passive `1/N` even before trading costs:

| Slice | Observations | Mean gross (%/wk) | t-stat | Hit rate | Annualized gross |
| --- | --- | --- | --- | --- | --- |
| Positive-90d coin-weeks (`> 0`) | 606 | +1.40% | +3.32 | 51.65% | — |
| Negative-90d coin-weeks (`<= 0`) | 476 | +0.66% | +1.39 | 52.31% | — |
| Gross strategy weekly (0% on cash) | 623 | +0.89% | +2.74 | 33.07% | +46.4%/yr, vol 58.7%, SR +0.79 |
| Gross `1/N` weekly (`BTC-USD`/`ETH-USD`) | 623 | +1.27% | +3.18 | 54.25% | +66.2%/yr, vol 72.0%, SR +0.92 |

**Did the thesis hold? Only partially — refuted against its target criteria.** The turnover diagnosis was confirmed: moving from a 7-day to a 90-day lookback cut turnover 4×, raised net returns by +10.2%/yr, and lifted net Sharpe from +0.56 to +0.71, while positive-90d coin-weeks earned more than twice the mean return of negative-90d coin-weeks (+1.40% vs +0.66%/wk). Yet three explicit refutation criteria triggered: (1) costs still consumed 67% of gross Sharpe (over Carver's 33% limit), driven by wide Abdi–Ranaldo CHL spreads on volatile crypto bars; (2) negative-90d coin-weeks still averaged +0.66%/wk (strong post-crash rebounds occur while trailing 90-day returns remain negative), so stepping into cash reduced gross Sharpe (+0.79 vs +0.92 for `1/N`) even before costs; and (3) net Sharpe (+0.71) remained well below `1/N` buy-and-hold (+0.94).

## What it did without

- **A cross-section of coins with dead coins included (#663).** Liu, Tsyvinski and Wu (2022) rank a cross-section of 100–1,500 coins; on two survivor coins (`BTC-USD`, `ETH-USD`), unconditional long returns are +49%/yr, making any cash-timing rule hard to beat `1/N` on mean return.
- **A dedicated crypto exchange cost model.** The harness prices fills using IBKR US stock fees plus daily Abdi–Ranaldo CHL spreads derived from 24/7 high-low ranges, which produces wide spread estimates on high-volatility crypto bars.
- **The full paper.** Only the abstract and summary findings of Liu and Tsyvinski (2021) were read before testing; #1158 asks for a full review.

## Literature issues opened

- #1158: Liu and Tsyvinski (2021), *Risks and returns of cryptocurrency* (*The Review of Financial Studies*). Liu, Tsyvinski and Wu (2022) and Carver (2015) are already reviewed in `docs/literature/`.

## Its family's trials (2026-12-02, #1256)

`bitcoin-momentum-180d` joined the family after this unit's run, so its deflated Sharpe ratio now counts 4 trials, not 3 (#1217). The rule, its data and its Sharpe ratio are unchanged, so the trial count alone moves its DSR, from 0.965 to 0.9498, just under the level of 0.95. **Its verdict label changes from candidate to rejected.**

**2026-12-03 (#1701):** BTC-USD and ETH-USD now take their prices from Coinbase Exchange, a regulated venue, not from Yahoo Finance's composite of crypto exchanges. So the rerun starts on 2015-10-20, not 2014-12-23. The Sharpe ratio went from +0.55 to +0.72. The verdict doesn't change: rejected.
