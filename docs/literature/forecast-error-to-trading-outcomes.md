# From Forecast Error to Trading Outcomes in Hourly Bitcoin

**Citation.** Jan Wołyniak and Robert Ślepaczuk (University of Warsaw, Faculty of Economic Sciences, Quantitative Finance Research Group). "From Forecast Error to Trading Outcomes: A Chronological Decision-Layer Evaluation of Frozen Models in Hourly Bitcoin." Preprint, [arXiv:2612.03609](https://arxiv.org/abs/2612.03609), v1, 2 December 2026, q-fin.ST with q-fin.CP, CC BY 4.0, 43 pages. Preprint, no venue given. The code is at [janwolyniak/Zeroshot_forecasting](https://github.com/janwolyniak/Zeroshot_forecasting) (MIT). The price and forecast files are "not bundled with the code". The BTC/USD data come from Bitstamp, under Bitstamp's terms. The paper states no funding and no AI or tool disclosure.

**Status.** **Planned.** #1675 would add the paper's circular-shift timing placebo to the harness's checks for strategies that are seldom in the market. The rest of the paper agrees with checks that the repo already has.

**Read.** Read on 2026-12-03 through a `web-fetch` subagent, from the arXiv abstract page and the HTML full text. The subagent fetched the HTML in three parts by offset. It returned the abstract, Sections 1 to 6 and Appendices A to C in the source's own words, with every table. It saw the three figures only as captions. It did not fetch the PDF, the TeX source or the code. The MAE comparison in *Use in this repo* is my reading of Tables 2 and 4, not the paper's.

## Summary

**Claim.** A lower forecast error does not give a better trading result. Seven families of frozen time-series foundation models go through one causal decision layer on hourly bitcoin. Every annually selected account loses money, and cash beats every model account.

**Method.**

- **The forecasts.** 45 streams from seven families: Chronos, Chronos-2, Moirai, TimesFM, TiRex, TOTO and TTM. Horizons are 1, 3, 5, 20 and, for Chronos-2, 40 hours, each reduced by its first step or its mean. The context is 512 hourly bars. No model is fine-tuned. The authors replay the archived forecasts, and do not make them again.
- **The data.** Bitstamp BTC/USD, built into hourly bars from a minute archive. 2017 is the calibration year. The test has 65,646 hourly return intervals, from 22 January 2018 to 20 July 2025.
- **The decision layer.** The edge is the forecast over the price, less 1. The exposure is +1 above a threshold τ, −1 below −τ, and 0 between. The threshold comes from a grid of 21 bands, 0.125% to 30%. The layer chooses the band with the highest IR* (annual return over annual volatility) on the last 8,760 completed rows, or cash.
- **The annual selection.** On each 1 January, each family chooses one stream, or stays flat. The choice uses IR* on the preceding 24 months, from intervals completed before the boundary. The thresholds still adapt within the year. The authors call it a walk-forward choice.
- **The fills and the costs.** Each trade fills at the minute open one minute after the bar closes. The cost is 10 bp for each unit of exposure that opens or closes, so a reversal pays twice. The authors say this cost follows "a literature convention" and is not a venue's tariff.
- **The controls.** Cash, buy-and-hold, and persistence for the forecast error. Momentum, reversal and context-mean rules use the same threshold selector. There are also activation-matched controls, and 499 circular shifts of each year's exposure pattern as timing placebos.
- **The statistics.** Paired, year-stratified circular block bootstraps, with 168-hour blocks, and 24 and 720 as sensitivities. A maximum statistic adjusts the bands across 28 model–control contrasts. Holm adjusts the seven Diebold–Mariano tests.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| H1 forecasts, 65,134 contexts | MAE of the seven families, against persistence | USD 137.51 to 184.62, against 135.31 |
| The same | direction accuracy | 49.85% to 51.29% |
| The same, Diebold–Mariano with Holm | families worse than persistence at p < 0.01 | 7 of 7 |
| Annual selection, 10 bp, one-minute delay | cumulative net return of the seven accounts | −47.03% to −6.84% |
| Common H1 panel, no annual selection | cumulative net return | −48.09% to −2.29% |
| Buy-and-hold BTC | cumulative net return, and maximum drawdown | 918.57% and 77.22% |
| Reversal control | cumulative net return | −4.06% |
| Annual accounts | share of return rows with exposure | 0.003% to 0.416% |
| Annual selection | family–years that chose cash | 20 of 56 |
| Training IR* against the next year's return | Spearman correlation, and 95% interval | 0.069, about [−0.36, 0.36] |
| The same, 36 choices that were not cash | the next year's returns | 10 positive, 8 zero, 18 negative, mean about −3.6% |
| Every model–control contrast, H1 and annual | adjusted intervals that include zero | all |
| 80% power, against buy-and-hold and against reversal | absolute effect needed | 119–126 and 17–27 percentage points |
| TiRex, threshold history of two years, not one | annual net return | 65.75%, not −7.42% |
| Non-primary cost and delay cells | cells with a positive net return | 19 of 105 |

## Where the claims go beyond the evidence

**The protocol came after the data.** The authors say so: the protocol "was specified after inspecting the historical sample". The choices are causal in time, but the test is not an untouched holdout.

**Few trades carry the result.** The accounts are in the market on 0.003% to 0.416% of the hours. TOTO's annual account has one episode. The 65,646 intervals overstate the evidence, and the authors state this limit.

**The search is not counted.** The paper adjusts across its 28 contrasts, but not for the 45 streams, the 21 bands, the windows and the objectives tried. It computes no deflated Sharpe ratio and no PBO. The sensitivities show how much a choice moves the result: one window change turns TiRex from −7.42% to +65.75%.

**The intervals can't tell the models from the controls.** Every interval includes zero. With 80% power only at an effect of 119 to 126 points against buy-and-hold, the null result is weak evidence either way. The authors say the record "cannot distinguish the model procedures from the active controls".

**No random-signal null.** The circular shifts keep each year's exposure pattern and move its timing. That tests timing, not the selection of the configuration, as the authors note.

**The fills are not executable quotes.** A minute open is not a bid–ask fill. The archive has 106,517 zero-volume, unchanged-price minutes in the main sample. There is no spread, impact, borrowing or funding cost, so the shorts are free to hold.

**Pretraining may overlap the test.** The authors say "pretraining overlap is unresolved". A model that saw 2018–2025 bitcoin in pretraining has leakage. The null result makes this less pressing.

**Credit.** The authors keep the forecast error and the trading result apart, and they test both against simple controls. They report every loss, release the code, and state each limit above themselves.

## Use in this repo

**The verdict already judges trading, not forecast error.** The verdict (`open_familyoffice/evaluation/verdict.py`, protocol version 6) uses net returns over the bills, against a benchmark, with costs. No check uses a forecast's error. This paper supports that design. In Table 2, every family has a higher MAE than persistence. In Table 4, the account with the highest MAE (Moirai, USD 184.62) loses the least (−6.84%). `scoring.compare` stays the right test of a forecast against a random walk, as `ml-stock-price-forecasting.md` says. A forecast that passes it is still not a strategy.

**The repo's hourly crypto strategies fail in the same way.** The verdict rejects all seven hourly BTC or ETH strategies in `backtests/`. Their Sharpe ratios are −0.06 to −0.29. Their costs are 61% to 118% of capital. Examples are `crypto-intraday-momentum` (Sharpe −0.29, costs 101%) and `eth-btc-momentum-hourly` (Sharpe −0.11, costs 118%). The paper's accounts lose even at 10 bp. The repo's BTC-USD fee is `coinbase-advanced-us`, the Intro tier at 0.5% maker and 0.9% taker (`open_familyoffice/costs/costs.py`). That is up to nine times the paper's charge. So the repo's costs are not too low for this market.

**The fill timing differs, and #1261 holds that choice.** The paper fills one minute after the bar closes. The harness fills at the close of the bar after the newest data, one hour later for an hourly rule. The paper tests a 60-minute delay. It makes some accounts positive, such as TiRex at 33.56%. So an hour's delay alone does not decide the sign. I note this on #1261.

**Annual selection is a walk-forward choice, but it did not transfer.** Training IR* predicted the next year's return with a rank correlation of only 0.069. The repo's trial ledger (#7) and the DSR count each such choice as a trial. The paper's procedure is not worth copying into the harness's own model selection. It is evidence that a trailing score is a weak guide.

**The block bootstrap matches.** The paper's paired, circular block bootstrap is the same kind as `open_familyoffice/evaluation/stats/bootstrap.py` and `sharpe_test.bootstrap_test`. The paper's 168-hour block is a week of hours. The repo's `bootstrap.BLOCK` is 5 periods, which for an hourly strategy is five hours. Whether an hourly strategy needs a longer block is a question for #1675's work, not a change made here.

**What would change: a timing placebo (#1675).** The paper's circular shifts of an exposure pattern test whether the timing of a sparse strategy adds anything. `open_familyoffice/evaluation/stats/placebo.py` tests a parameter search with sign flips, which is a different question. Many repo strategies are in the market for a small share of the time, such as `crypto-intraday-momentum` at 4.2%. A shift placebo would show whether their entries beat entries at random times, with the same exposure. #1675 holds this.

**No question for the maintainer.** Nothing here changes the decision rule.
