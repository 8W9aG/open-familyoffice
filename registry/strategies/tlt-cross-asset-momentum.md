# Long Treasuries when they have beaten stocks over the year

Draw `draw-1202140447`: an explore draw for a quarterly strategy in the bond market. This thesis was written before any test.

## In brief

- **Claim:** Treasuries that beat stocks over the year keep rising, so hold them then.
- **Rule:** Each quarter, hold TLT while its 252-day return is above SPY's, else bills.
- **Result:** Sharpe -0.10 against TLT's +0.12 from 1993 to 2026, with a drawdown of 35% against 49%, under decision rule version 6 (#1562); rejected.

## The claim

Past stock-market returns predict bond returns with a negative sign, and past bond returns predict them with a positive sign. So at the start of each quarter, hold TLT, the 20+ year Treasury ETF, when its own return over the last 12 months is above SPY's, and three-month bills otherwise. The rule earns more per unit of risk than TLT bought and held, because it steps out of long bonds after strong years for stocks and weak years for bonds.

## The mechanism

Pitkäjärvi, Suominen and Vaittinen (2020) give slow-moving capital as the cause. After stocks rise, investors' risk appetite and the demand for safe assets change slowly, so money leaves bonds over months, not days. A rally in bonds also draws more money into them for months. The ones who lose are holders who rebalance into long bonds on a fixed calendar after a strong year for stocks.

## The sources

- Pitkäjärvi, Suominen and Vaittinen (2020), "Cross-asset signals and time series momentum", Journal of Financial Economics 136(1), 63–85. Its abstract, read on the VU Amsterdam research page: "past bond market returns are positive predictors of future equity market returns and past equity market returns are negative predictors of future bond market returns", with data from 20 countries. The full text is behind a paywall, so its sample period, its lookback and how it builds positions were not read. The split for the out-of-sample check is at its publication, 2020.
- `treasury-curve-carry`, `treasury-value-5y`: earlier timing rules for Treasuries, on the yield curve and on yield changes.

## The exact rule

- Ticker traded: TLT.
- Signal ticker: SPY, read with `ticker()`. It is listed in `tickers` only so that the rule can read it: a `when` that is true only on TLT keeps it out of the book (#1411).
- Horizon: quarterly, on daily bars.
- Signal: hold while `return(price, lookback) > return(ticker(SPY), lookback)`, with `lookback: 252` daily bars, about 12 months. This combines both signals in the direction the paper gives. It is my construction, not the paper's.
- Sizing: the whole book long TLT while the signal holds, else bills.
- Benchmark: TLT bought and held, set with `benchmark: TLT`.

## The result expected, and what refutes it

Expected: a net Sharpe ratio above TLT's, with a smaller drawdown, since it would be out of TLT for part of 2022 after strong stock returns in 2021.

Refuted if the net Sharpe ratio is at or below TLT's, or the deflated Sharpe ratio is below the harness's level.

## The result

The harness says **candidate**, but the label rests on 9 years before TLT existed. Run on 1993-02-01 to 2026-12-01, 8,520 daily periods, after the fix to late-listing benchmarks (#1414, PR #1423).

| Metric | Strategy, net | TLT bought and held |
| --- | --- | --- |
| A year | +1.7% | +3.3% |
| Volatility | 6.5% | 12.1% |
| Sharpe ratio | +0.29 | +0.33 |
| Max drawdown | -35.3% | -48.9% |

- The deflated Sharpe ratio is 0.953, just over the level of 0.95. StepM does not reject zero alpha, and its mean excess over TLT held is below 0.
- **TLT's first price is on 2002-07-30.** The run starts on SPY's first bar in 1993, so the first 9 years are bills, at a steady return with no drawdown, and they count in the deflated Sharpe ratio (#1353). From TLT's listing on, over 6,126 periods, its net Sharpe ratio is 0.11, against 0.27 for TLT held. On those years, the claim fails.
- It is in TLT 18% of the time. It held TLT in 2008 (+31%) and in 2009 (-22%), and lost 12% in 2021. It was out for most of 2022: it made 2% when TLT fell 31%, as the thesis expected.
- **After the paper's publication** (2020-12-31), over 1,488 periods, its Sharpe ratio is 0.38, against -0.49 for TLT. Almost all of that gap is 2022.
- Costs are 0.3% of capital: it trades a few times a decade.

Refuted. From TLT's listing on, its net Sharpe ratio is below TLT's, and StepM finds no alpha. It did step out of the 2022 bond crash, the one large event since publication, but one year cannot carry the claim. The candidate label should be read again when #1353 is fixed.

**Note, 2026-12-03 (#1562): the verdict is now rejected, not candidate.** The rerun for decision rule version 6 starts in 2002, not 1993: the harness now trims the bars before the rule can act (#1353). On that run the DSR is 0.704 over the raw returns too, so the verdict would change under version 5 as well. The rerun (`backtests/tlt-cross-asset-momentum.json`) has a DSR of 0.276, against 0.953 before. The failed gating checks are: deflated Sharpe ratio, StepM, excess after costs and tax. The text below is from the run before the change.
