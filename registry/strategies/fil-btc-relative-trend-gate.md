# Filecoin while bitcoin trends up and Filecoin beats bitcoin

Draw `draw-1215190943`: a revise draw for a daily strategy in the crypto market. It drew `fil-btc-trend-gate`, so this unit is a new trial in its family. This thesis was written before any test.

## In brief

- **Claim:** Gating Filecoin on its strength against bitcoin, as well as on bitcoin's trend, holds it only in rallies it takes part in.
- **Rule:** Each day, hold FIL-USD while BTC-USD and the FIL/BTC ratio close above their 50-day means, else bills.
- **Result:** Sharpe -0.67 against FIL-USD's -0.11 from 2021 to 2026, with a drawdown of 99.3% against 99.8%; rejected.

## The claim

Each day, hold FIL-USD while BTC-USD's close is above the mean of its last 50 daily closes, and the ratio of FIL-USD's close to BTC-USD's close is above the mean of its last 50 values. Hold bills otherwise. This rule earns more after costs than holding FIL-USD, and more than `fil-btc-trend-gate`, because it holds Filecoin only in a crypto rally that Filecoin takes part in.

## What failed in the unit it revises

`fil-btc-trend-gate` held FIL-USD while bitcoin closed above its 50-day mean. Its Sharpe ratio was +0.15 against the coin's -0.10, its drawdown was 98% against 99.8%, and it was rejected. Its write-up gives the cause: Filecoin fell through many of bitcoin's rallies after 2021, so a gate on bitcoin's trend kept the book in a coin with its own long decline. Its excess over BTC-USD was negative.

The family's two other trials did not fix this. `fil-btc-own-trend-gate` added Filecoin's own trend (its close above its 50-day mean). The coin's close crossed its mean often, costs took 80% of its Sharpe ratio, and its drawdown stayed at 97%. `fil-btc-efficient-trend-gate` added Kaufman's efficiency ratio. It cut the drawdown to 67% by holding bills on 95% of days, but on its days in the coin it earned less than the coin, and a random holding of the same size did as well.

Neither gate asked the question that the root's failure raises: in this bitcoin rally, does Filecoin go up with bitcoin, or does it fall against it? This revision reads that directly, from the FIL/BTC ratio. The ratio removes the market's common move, so its trend is Filecoin's own trend against the market. A gate on it stays out of the coin when bitcoin rises and Filecoin lags.

## The mechanism

Liu, Tsyvinski and Wu (2022) find one crypto market factor that carries much of the variation of coin returns, and a momentum factor across coins: coins that did better than others in recent weeks keep doing better. Filecoin's price is the market's move times Filecoin's move against the market. The root's gate reads the first part. The FIL/BTC ratio is the second part, measured against bitcoin, which is most of the market. A rule that needs both to trend up holds the coin only when the market and the coin's relative strength agree.

Detzel, Liu, Strauss, Zhou and Zhu (2021) give a model in which holders of an asset with hard-to-value fundamentals learn its value slowly from past prices, so that the price over its moving average forecasts returns, and find this for bitcoin. Filecoin has no cash flows either. If its holders also learn slowly, a coin that keeps losing ground against bitcoin keeps doing so, and the holders who buy it in a market rally lose to the rule.

## The sources

- Detzel, A., Liu, H., Strauss, J., Zhou, G. and Zhu, Y. (2021). Learning and predictability via technical analysis: Evidence from bitcoin and stocks with hard-to-value fundamentals. *Financial Management* 50(1), 107–137. <https://doi.org/10.1111/fima.12310>. This is the main source of the family's trend gates, and stays the main source here. Its full text is paywalled (#1064), so its sample end isn't known here. It was published in 2021, and the backtest is split there, as for the units it revises.
- Liu, Y., Tsyvinski, A. and Wu, X. (2022). Common risk factors in cryptocurrency. *Journal of Finance* 77(2), 1133–1177 ([review](../../docs/literature/crypto-risk-factors.md)). It gives the market factor and coin momentum that the two parts of the gate read. It ranks many coins over weeks. It does not test a gate on one coin's ratio to bitcoin.

## What the dependency graph says

FIL-USD is not a member of the dependency graph (build of 2026-12-08), and neither FIL-USD nor BTC-USD has a ticker report in `docs/tickers/`. So the thesis uses no graph edges.

## The exact rule

- Ticker traded: FIL-USD (Coinbase Exchange). Ticker read, not traded: BTC-USD (Coinbase Exchange).
- Each day, at the close: if BTC-USD's close is above the mean of its last 50 daily closes, and FIL-USD's close divided by BTC-USD's close is above the mean of the last 50 values of that ratio, hold all of the book in FIL-USD. Else hold bills.
- Parameters: `window: 50`, kept from the revised units, not tuned.
- Family: `fil-btc-trend-gate`. This is its fourth trial.
- Benchmark: buy and hold FIL-USD, as for the family.

## The result expected, and what refutes it

Expected: a Sharpe ratio after costs above FIL-USD's (about -0.10) and above `fil-btc-trend-gate`'s +0.15, and a largest drawdown clearly smaller than the root's 98%. The rule should be in the coin on fewer days than the root's 52%.

Refuted if the rule's Sharpe ratio after costs isn't above `fil-btc-trend-gate`'s +0.15, or if its largest drawdown isn't below 90%. If it passes those but its days in the coin earn less than the coin on the same days, the gate's choice of days didn't hold, as for `fil-btc-efficient-trend-gate`.

## The result

`uv run python scripts/backtest.py fil-btc-relative-trend-gate`, from 2021-01-29 to 2026-12-14 (2,146 daily bars), after Coinbase's costs and before UK tax. Verdict: **rejected**.

| | The rule | `fil-btc-trend-gate` | FIL-USD bought and held |
| --- | --- | --- | --- |
| Return a year | -40.9% | -15.4% | -50.1% |
| Volatility a year | 60% | 84% | 113% |
| Sharpe ratio | -0.61 | +0.14 | -0.10 |
| Largest drawdown | -99.2% | -98.1% | -99.8% |

- It was in FIL-USD on 19% of days, in 55 separate holdings, against 52% for the root. Its mean excess over the benchmark is negative, so the "excess after costs and tax" check failed.
- It failed the deflated Sharpe ratio (DSR 0.007 against 0.95, over 4 trials in the family) and StepM, which doesn't reject a zero alpha.
- Its return before costs isn't positive, so costs took all of its Sharpe ratio.
- On its 416 days in the market, it lost 0.32% a day, and earned 0.22% a day less than the coin on the same days (in-market PSR 0.19). An exposure-matched random holding of the coin did better than the rule in 98% of draws (null p-value 0.98). So the gate chose worse days than chance. Its excess over BTC-USD, the market's competitor, is negative.
- **After the source.** The backtest is split at Detzel et al.'s publication (2021-12-31). Before it, over 337 bars, the rule's Sharpe ratio was +1.27 against the coin's +1.05. After it, over 1,809 bars, it was -1.35 against the coin's -0.38. The edge didn't hold after the source.
- The family rerun recounts the three earlier units over 4 trials. All three stay rejected. With data to 2026-12-14, `fil-btc-trend-gate`'s Sharpe ratio is now +0.14 and `fil-btc-efficient-trend-gate`'s +0.09.

**Did the thesis hold?** No. Both tests of the refutation are met: the Sharpe ratio of -0.61 is below the root's +0.14, and the drawdown of 99.2% is not below 90%. It did worse than the coin too. The gate did not pick days of relative strength that continued. On the days it held Filecoin, the coin did worse than on a random set of days of the same size. A likely cause, not tested: a close of the FIL/BTC ratio above its 50-day mean in Filecoin's decline was most often a short spike against bitcoin, which then reversed. So in this coin, over 50 days, relative strength against bitcoin reverted, and did not persist as the coin momentum of Liu, Tsyvinski and Wu (2022) does across many coins over weeks. Across four trials, no gate in this family found days in Filecoin that beat a random holding of the coin.

## What it did without

- **One survivor.** Filecoin is one altcoin, the family's coin. Coin momentum is a cross-section result: it ranks many coins. A test of relative strength against bitcoin across many altcoins, with the dead ones, needs a survivor-free crypto dataset (#663), as `fil-btc-trend-gate` records under `wanted`.
- **A short sample with no crisis window.** Filecoin's Coinbase series starts in 2021, so the sample covers one crypto bear market and none of the harness's crisis windows.
- **The paper.** Detzel et al. (2021) is paywalled (#1064), so its sample end wasn't read, and the split is at its publication.
- **Bad ticks.** The data check flagged 21 moves over 4σ, the largest +78% on 2025-11-07. They are likely real moves in a thin altcoin.

## Literature issues opened

None. Detzel et al. (2021) is #1064, and Liu, Tsyvinski and Wu (2022) has a review in `docs/literature/crypto-risk-factors.md`.

## Note, 2026-12-30: an exit sells the units that remain after its costs

#4000 changed how many units an exit sells after costs, and reran only the futures records. This record still had the old exit costs, and #4893 reran it at the record's own time. 56 of 2,147 days change by more than 0.02 points, and the largest change is 0.07 points. The Sharpe ratio goes from −0.672 to −0.666, the return a year goes from −43.3% to −43.1%, and the largest drawdown stays 99.3%. The verdict stays *rejected*. The text above keeps the figures of the earlier run.
