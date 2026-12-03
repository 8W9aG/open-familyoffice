# Long-only and long-short time-series momentum, equal weights, monthly

Draw `draw-1203111130`: an explore draw for a monthly portfolio in the futures market, with `equal` weighting suggested and `time-series-momentum-futures-slots` among the suggested strategies. This thesis is committed before any test.

## The claim

An equal-weight portfolio of two monthly time-series momentum strategies has a higher net Sharpe ratio than each of the two strategies alone:

- `time-series-momentum-futures-slots`: long-only trend in eight CME futures (`ES`, `NQ`, `ZN`, `ZB`, `6E`, `GC`, `HG`, `ZC`). Each contract has a fixed slot of 1/8. A slot is long while the contract's 252-weekday return is above 0, and in bills when it is not.
- `time-series-momentum`: long-short trend in six assets (`SPY`, `TLT`, `GC`, `CL`, `EURUSD`, `BTC-USD`). Each asset is long after a positive 252-weekday return and short after a negative one, with inverse-volatility weights over 63 bars, at a gross of 1.

Each strategy has half of the capital at all times (`weighting: equal`).

## The mechanism

- **The long-only book misses the short side.** Hurst, Ooi and Pedersen (2017) find that trend following earns most in long bear markets, and much of that comes from short positions. The slots book can't be short: in a bear market its slots go to bills, so it earns bills where a full trend book earns from the fall. The long-short sleeve is short in those periods, for example in bonds in 2022 and in crude oil and stocks in 2008.
- **The two books hold different assets.** Only gold (`GC`) is in both. The long-short sleeve adds crude oil and Bitcoin, which the slots book doesn't hold. The slots book adds the Nasdaq, the ten-year note, copper and corn. So the two sleeves' returns are not the same series, even though both read the same 252-day signal.
- **Fixed weights read no variance.** The slots book is in bills for part of the time, so its spread is low then. A windowed weighting would move capital away from the sleeve with the higher spread, which here is the long-short sleeve. Fixed halves can't do that (DeMiguel, Garlappi and Uppal 2009).

Who loses: the holders of trend that is cut off at the start of a trend reversal, as in Moskowitz, Ooi and Pedersen (2012): investors who under-react to news and then over-react later, and hedgers who pay to move risk. In a bear market, the short side earns from the sellers who sell late.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250 (`docs/literature/time-series-momentum.md`). The rule of both sleeves.
- Hurst, B., Ooi, Y. H. and Pedersen, L. H. (2017). A century of evidence on trend-following investing. *Journal of Portfolio Management* 44(1), 15–29 (`docs/literature/century-of-trend-following.md`). The reason to expect earnings from the short side in bear markets.
- DeMiguel, V., Garlappi, L. and Uppal, R. (2009). Optimal versus naive diversification (`docs/literature/optimal-versus-naive-diversification.md`). The reason for fixed weights.

None of these sources gives a rule for this mix of two books, so the spec has no `source`, and the backtest has no split at a source's date.

**A selection to declare.** The registry has six monthly strategies that trade futures. Three of them are long-only trend books on the same eight contracts (`-long`, `-slots`, `-slow`), and a mix of two of them would hold almost one series. `commodity-futures-same-month` has a net Sharpe ratio of −0.42, so it can't improve a mix. That leaves `time-series-momentum` as the only partner with a different side and different assets. I know both sleeves' results on their own samples: `time-series-momentum-futures-slots` is `rejected` (Sharpe +0.38, drawdown −16%, 2001–2026), and `time-series-momentum` is `rejected` (Sharpe +0.27, drawdown −24%, 1994–2026). I didn't compute their correlation before this thesis. This test is not out of sample.

## The exact rule

- Holdings: `time-series-momentum-futures-slots` and `time-series-momentum`, each with the parameters of its registered spec.
- Weighting: `equal`, so each strategy has a share of 1/2. There is no window.
- Horizon: `monthly`, the horizon of the two holdings.
- Venue and tax: the harness's default venue and the UK tax regime, with `DTB3` as the risk-free rate. Orders of the two strategies on `GC` net out before costs.
- Benchmarks: the harness's buy-and-hold of the tickers, cash (`DTB3`), and each strategy alone.

## The result expected, and what refutes it

Expected: a correlation of the two sleeves' monthly net returns between +0.2 and +0.6; a net Sharpe ratio over the shared sample above that of each sleeve alone, between +0.35 and +0.55; and a maximum drawdown smaller than that of `time-series-momentum` alone. In 2008 and 2022 the portfolio should earn more than the slots sleeve alone.

Refuted if the portfolio's net Sharpe ratio, on the shared sample, is not higher than that of the better sleeve alone on the same days. It is also refuted if, in both 2008 and 2022, the long-short sleeve earns less than the slots sleeve, because then the short side did not earn in the bear markets.
