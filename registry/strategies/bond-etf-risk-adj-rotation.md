# Weekly risk-adjusted rotation across bond ETFs, always invested

Draw `draw-1213105848`: a revise draw for a weekly strategy in the bonds market, on `bond-etf-risk-adj-momentum`. This unit is the fourth trial in that family. This thesis is committed before any test.

## The claim

Each week, rank `AGG`, `IEF`, `HYG` and `TLT` by six-month total return over six-month volatility, both on prices with dividends reinvested, and hold the top two at 50% each. There is no absolute trend gate, so the book is always fully in bonds. The relative rotation between duration and credit should beat buy and hold of the four funds after costs and UK tax.

## What failed before

The family has three trials, and each one is `rejected`:

- `bond-etf-risk-adj-momentum`: Sharpe +0.14 against buy and hold's +0.21, with a drawdown of 12% against 26%.
- `bond-etf-risk-adj-momentum-tr`: the same rule on total return (#1251). Sharpe +0.20 against +0.21, with a drawdown of 14% against 26%.
- `bond-etf-tsmom-12m`: every fund whose 12-month total return beats bills. Sharpe +0.20 against +0.23, with a drawdown of 17% against 26%.

Each trial cut the drawdown, but each one failed the deflated Sharpe ratio, StepM and the excess after costs and tax. Each trial has an absolute gate: a fund with a negative trend goes to bills. The bills earn less than the funds' coupons, so the book loses carry when it is out of the market. The parent's slot decomposition showed this. The funds that the gate excluded earned +7.58 bp a week before costs, near the +8.30 bp of the funds that the rule selected. The gate cut risk, but it did not find losers. Bills earned only +4.63 bp a week.

This revision removes the gate. It keeps the part of the rule that can find a difference between funds: the relative rank of duration against credit.

## The mechanism

Duration (`IEF`, `TLT`) and credit (`HYG`) move in opposite directions in a flight to safety (Baele, Bekaert, Inghelbrecht and Wei 2020). Bond and credit returns show medium-term trends (Moskowitz, Ooi and Pedersen 2012; Asness, Moskowitz and Pedersen 2013; Jostova, Nikolova, Philipov and Stahel 2013). So the segment with the better six-month risk-adjusted trend should keep the lead for some weeks. When credit sells off, the rank moves the book to Treasuries. When rates rise and credit holds, it moves the book to credit and aggregate bonds. Volatility scaling stops `TLT`, with three times the volatility of `AGG`, from winning the rank on size alone.

The book always holds bonds, so it keeps the coupon carry that the gated trials lost. Those who lose to it are holders of a fixed mix who keep long duration through a rate rise, or high yield through a credit sell-off.

## The sources

- Moskowitz, T. J., Ooi, Y. H. and Pedersen, L. H. (2012). Time series momentum. *Journal of Financial Economics* 104(2), 228–250. Reviewed in `docs/literature/time-series-momentum.md`. It is cited for the persistence of bond trends, not for this rule, so the spec sets no `source` split.
- Asness, C. S., Moskowitz, T. J. and Pedersen, L. H. (2013). Value and momentum everywhere. *Journal of Finance* 68(3), 929–985. Reviewed in `docs/literature/value-momentum-everywhere.md`. It reports cross-sectional momentum across government bonds.
- Jostova, Nikolova, Philipov and Stahel (2013), *Review of Financial Studies*, and Baele, Bekaert, Inghelbrecht and Wei (2020), *Review of Financial Studies*. Only their citations and summary findings were read, for the parent. #1249 and #1250 ask for full reviews.
- No source states this exact rule. The 126-bar window, the top two and the weekly cadence are the parent's, and are not tuned here.

## What the dependency graph says

There is no research report on `AGG`, `IEF`, `HYG` or `TLT` in `docs/tickers/`. The thesis uses no edge of the graph and sets no `edges`.

## The exact rule

- Tickers: `AGG`, `IEF`, `HYG` and `TLT`, daily bars from Yahoo Finance.
- Horizon: `weekly`.
- Parameters: `window: 126`, `top: 2`.
- Score: `ratio(return(price(dividends: reinvested), window), volatility(price(dividends: reinvested), window))`.
- Condition: none.
- Sizing: `weights: equal`, `side: long`, `top: top`. So the top two funds each hold 50%. Before `AGG` lists, the book holds `IEF` and `TLT`.
- Benchmark: the default, buy and hold of the four funds, and `1/N`.

## The result expected, and what refutes it

Expected: a mean excess over buy and hold after costs and UK tax above zero, a net Sharpe ratio above buy and hold's, and a deflated Sharpe ratio of at least 0.95 over the family's four trials. The drawdown should be smaller than buy and hold's, but larger than the gated trials' 12% to 17%, because the book stays in bonds through 2022.

Refuted if the mean excess over buy and hold after costs and tax is at or below zero, or the net Sharpe ratio is not above buy and hold's. In that case, the relative rank of these four funds adds no return beyond holding all of them, and the family's drawdown cut came only from time in bills.
