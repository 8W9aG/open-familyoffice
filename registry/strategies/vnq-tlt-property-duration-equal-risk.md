# VNQ and TLT held together at equal risk

Draw `draw-1228064403`: a revise draw for a monthly real estate strategy. It revises [`vnq-tlt-property-duration-barbell`](vnq-tlt-property-duration-barbell.md). This thesis was written before any test.

## The claim

`VNQ` and `TLT` held together at all times, each weighted by the inverse of its volatility, earn a higher net Sharpe ratio than the two funds in equal shares, with a smaller drawdown.

## What failed in the parent, and what this changes

The parent held only the stronger fund by 126-day return, and only while its 200-day return was above zero. Its record shows two failures:

- **It chose badly.** On the days that it held a fund, it earned less than the pair did. Its days in the market did better than only 5% of random days with the same exposure (`exposure null percentile` 0.052).
- **It gave up the offset.** It never held both funds, so a rise in one could not pay for a fall in the other. Its Sharpe ratio was +0.11 against +0.32 for `1/N`.

So this revision removes the choice, the trend gate and the volatility target. It keeps the two funds and the monthly horizon. The only decision left is how much of each fund to hold.

## The mechanism

- **Balance of risk.** `VNQ` is about twice as volatile as `TLT` (28% against 14% a year, from their reports). In equal shares, `VNQ` sets most of the pair's risk. At equal risk, each fund can offset the other.
- **Two causes of loss.** Pierzak (2025) finds that the worst REIT losses come in recessions with falling yields. Long Treasuries usually gain then.
- **Leverage aversion.** Asness, Frazzini and Pedersen (2012) argue that investors who can't borrow pay too much for the riskier asset. They lose to a holder who balances risk.

The offset can fail. Banati et al. (2015) find a positive bond beta in REITs once equity factors are held fixed. So when yields rise quickly, both funds can fall together, as in 2022. This rule has no defence against that, and more `TLT` than equal shares makes it worse.

## The sources

- **Asness, Frazzini and Pedersen (2012)**, "Leverage Aversion and Risk Parity", reviewed in [`docs/literature/leverage-aversion-risk-parity.md`](../../docs/literature/leverage-aversion-risk-parity.md). This is the main source. Its data ends in June 2010, and it was published in January/February 2012. The paper balances stocks and bonds from three years of monthly returns, and adds leverage. This unit uses one year of daily returns and no leverage, so it tests the paper's idea and not its portfolio.
- **Maillard, Roncalli and Teïletche (2010)**, reviewed in [`docs/literature/equal-risk-contribution.md`](../../docs/literature/equal-risk-contribution.md). With two assets, inverse volatility gives equal risk contributions whatever the correlation is. Their backtests use one year of daily returns and a monthly rebalance, as this rule does.
- **Banati, van Hofwegen, Wander and Tremblay (2015)**, reviewed in [`docs/literature/reit-interest-rate-risk.md`](../../docs/literature/reit-interest-rate-risk.md), and **Pierzak (2025)**, reviewed in [`docs/literature/reits-rising-falling-rates.md`](../../docs/literature/reits-rising-falling-rates.md).

## What the dependency graph says

The reports on [`VNQ`](../../docs/tickers/VNQ.md) and [`TLT`](../../docs/tickers/TLT.md) (section 4 of each) find no usable edge into either fund. This rule forecasts nothing, so it uses no edge.

## The exact rule

- **Each month:** weight each fund by 1 over the standard deviation of its last 252 daily returns. The shares sum to 1.
- **No other signal:** the book is always invested. Until `VNQ` has a year of bars, in late 2005, it holds `TLT` alone. That part of the record tests nothing about the claim.
- **Benchmark:** the harness's default, which is the two funds bought and held, and `1/N` of them.
- **Parameter, fixed before the test:** `window: 252`, from Maillard et al. No other value was tried.

**What I knew before the test.** I had read both funds' reports and the parent's record. So I knew that `VNQ` lost 73% to 2009, that `TLT` lost 31% in 2022 and that `1/N` scored +0.32. I also knew that `tlt-hyg-risk-parity-hourly`, the same idea on two bond funds, beat its benchmark but was rejected. I chose the change because the parent's choice of fund failed, and that is hindsight. So this is a second trial in the family.

## The result expected, and what refutes it

**Expected:** a net Sharpe ratio 0.02 to 0.10 above that of `1/N`, a drawdown under 35%, and little cost. The gain should come mostly before 2020. A pass is unlikely: a gap that small is hard to tell from luck in 20 years of returns.

**Refuted** if the net Sharpe ratio is not above that of `1/N`, or if the drawdown is not smaller.
