# A multi-asset trend rule, two crypto gates and a chip-stock switch, each sized from its own past risk, daily

Draw `draw-0102132313`: an explore draw for a daily portfolio in the FX market. It suggested four strategies and the `shared_pool` weighting, and this unit takes all five as drawn. This thesis was written before any test of this unit.

## In brief

- **Claim:** Four timing rules on different assets, at fixed shares of the risk, beat the best of them alone.
- **Rule:** Hold a multi-asset trend rule, a chip-stock switch and two crypto gates at 2.5% a year for each asset class, and keep unused capital in bills.
- **Result:** +6.76% a year against bills' +3.82% from 1981 to 2027, with Sharpe +0.66 and a drawdown of 7.9%; paper trade.

## The claim

Four timing rules on different assets, each with a fixed share of the risk and with idle capital in bills, have a higher Sharpe ratio over bills together than the best of them has alone.

## The mechanism

- **The rules read different things.** `time-series-momentum-long-nofut-sized` follows the 12-month trend of nine ETFs and currency pairs, `EURUSD` and `USDJPY` among them. `tsm-aapl-foundry-integrator-switch` holds the stronger of two technology stocks. `crypto-baa-turn` holds bitcoin and ether unless the US credit spread is high and still widening. `fil-btc-trend-gate` holds Filecoin while bitcoin is above its 50-day mean.
- **An exit to bills lowers the portfolio's risk.** In a shared pool, each rule asks only for the capital that it uses. The capital of a rule in bills doesn't go to the others. So when several rules exit in one sell-off, the whole portfolio shrinks.
- **Equal capital would be a bet on crypto.** Filecoin's rule has a volatility of 84% a year and the trend rule's is 5%. A size from past volatility gives each asset class about the same say, with no forecast of returns (Maillard, Roncalli and Teïletche, 2010).
- **Who loses:** investors who hold through a downtrend, and holders of coins who sell only after a credit shock has passed.

**The weak points.** The two crypto rules hold assets that fall together. The trend rule holds `SPY`, `QQQ` and `IWM` in most years, so it moves with the technology stocks. Currencies are a small part of the risk, because only the trend rule holds them.

## The sources

- Maillard, Roncalli and Teïletche (2010), reviewed in `docs/literature/equal-risk-contribution.md`, for equal shares of the risk.
- Harvey and others (2018), reviewed in `docs/literature/impact-of-volatility-targeting.md`: scaling to a constant volatility cuts the left tail in each asset class.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`, for the equal mix as the rival to beat.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`, for the trend rule.
- Each other member's source is in its own write-up.

No source tests this mix. A portfolio spec has no `source` field, so the harness gives no split at a source's date.

## Hindsight

I read the four members' records before I wrote this. I didn't choose the members by those records: the draw suggested them, and two of them are poor. Alone, `crypto-baa-turn`, `fil-btc-trend-gate` and the trend rule are rejected, and the switch is a candidate. So the spec doesn't set `chosen_by_results`. Three kinds of hindsight remain:

- **The stocks are winners.** `tsm-aapl-foundry-integrator-switch` holds Apple and TSMC, which were picked in 2026 from the largest companies. Its return before then is flattered, and so is this portfolio's.
- **The coins are survivors** (`docs/literature/crypto-survivorship-bias.md`).
- **I knew each member's volatility** when I split the risk by asset class and not by rule.

## What the dependency graph says

Nothing that the rule uses. Section 4 of `docs/tickers/EURUSD.md` and of `docs/tickers/TSM.md` report no usable edge into either ticker. `USDJPY`, `ETH-USD` and `FIL-USD` have no report. The portfolio rests on no edge.

## The exact rule

- **Members, as drawn:** `time-series-momentum-long-nofut-sized` (monthly), `tsm-aapl-foundry-integrator-switch` (monthly), `crypto-baa-turn` (weekly) and `fil-btc-trend-gate` (daily).
- **Weighting:** `shared_pool`, with a budget of 100% of the capital.
- **Size:** each of three asset classes has a target volatility of 2.5% a year: the trend rule, the stock switch, and crypto. The two crypto rules share theirs, at 1.25% each. A member's size is its target over the volatility of its daily returns over bills so far, from its first position to the day before. The 2.5% is the number of `equities-weekly-four-assets-past-risk-pool`. I tried no other.
- **Warm-up:** 365 days after a member's first position. Its share is in bills until then.
- **Band:** a new size takes effect only when it is more than 5% from the size in use.
- **Pro rata:** when the members ask for more than 100% together, each new request is scaled down.
- **Benchmark:** three-month bills.

## The result expected, and what refutes it

Expected: a Sharpe ratio over bills of +0.6 to +0.8 for the full run, a volatility of 2.5% to 4.5% a year, and a maximum drawdown under 10%.

All Sharpe ratios below are over bills, from daily returns. "The sized years" start on the day when all four members have a size, early in 2022.

Refuted if one of these is true:

- The portfolio's Sharpe ratio isn't above that of each member alone, on the days since that member's first size.
- In the sized years, its Sharpe ratio isn't above that of an equal mix of the four members' returns, with no costs for the mix.
- The maximum drawdown is more than 13%, three times the volatility of three unrelated classes at 2.5% each.
- In the sized years, the two crypto rules give more than half of the variance.
- The deflated Sharpe ratio is below 0.95.

## The result

The harness says **paper trade**, but **the thesis is refuted**: one member alone beat the pool. The run covers 1981-10-02 to 2027-01-01, 16,004 periods, with `scripts/backtest_portfolios.py --betting`. It was the only run. All figures are net of costs and before UK tax, with dividends net of the tax withheld at source.

| Metric | This unit | Bills |
| --- | --- | --- |
| A year | +6.76% | +3.82% |
| Volatility | 4.4% | 0.3% |
| Sharpe ratio over bills | +0.66 | |
| Maximum drawdown | 7.9% | 0.0% |

Each check that decides the verdict passes. The five refutations, with Sharpe ratios from daily returns:

| Test | Result | Refuted? |
| --- | --- | --- |
| Above the trend rule alone, from 1995-02-03 | +0.78 against +0.60 | no |
| Above the stock switch alone, from 1983-11-03 | +0.67 against +0.51 | no |
| Above `crypto-baa-turn` alone, from 2016-11-16 | +0.88 against +0.94 | **yes** |
| Above `fil-btc-trend-gate` alone, from 2022-01-30 | +0.51 against −0.54 | no |
| Above the equal mix in the sized years, from 2022-01-30 | +0.51 against −0.24 | no |
| Maximum drawdown at most 13% | 7.9% | no |
| Crypto at most half of the variance in the sized years | 13% | no |
| Deflated Sharpe ratio at least 0.95 | 1.000, over 1 trial | no |

I drew 4,000 bootstrap samples of the paired daily returns, in blocks of 63 days. The 95% intervals of the gaps are:

- **Trend rule:** −0.02 to +0.39.
- **Stock switch:** −0.01 to +0.32.
- **`crypto-baa-turn`:** −0.72 to +0.64. So the test that refutes the thesis can't tell the two apart.
- **Equal mix:** −0.04 to +1.60.

Only the gap over Filecoin's rule is clear of zero.

## Don't read "paper trade" as an edge

**About half of the result comes from two stocks picked with hindsight.** The stock switch gives 48% of the return over bills, the trend rule 46%, `crypto-baa-turn` 9% and Filecoin's rule −2%. The switch holds `AAPL` and `TSM`, which were picked in 2026 because they had become two of the largest companies. No check of the harness measures that choice. The deflated Sharpe ratio counts one trial, and the spec doesn't set `chosen_by_results`, because the draw chose the members.

I measured the following after the test, so none of it is a test of the thesis:

- **Without the switch,** the other three parts have a Sharpe ratio of +0.69 from 1995-02-03, against the pool's +0.78. The 95% interval of the gap is −0.10 to +0.28. So the pool doesn't rest on the switch alone, but its first 12 years do: until 1995 no other member has a size.
- **In the sized years, the trend rule alone beat the pool,** at +0.75 against +0.51. Both crypto rules added risk and almost no return: +0.1% a year from `crypto-baa-turn`, and −0.5% from Filecoin's rule.

## Why the mix helped less than expected

- **The two large members move together.** In the sized years, the trend rule and the stock switch have a correlation of 0.54, and the trend rule can hold three US stock funds at once. They give 86% of the variance. So three shares of the risk act more like two.
- **Crypto had less than an equal share, mostly by design.** It gives 13% of the variance, against 45% from the switch and 41% from the trend rule. Two rules at 1.25% each, with a correlation of 0.38, have a volatility near 2.1% together, not 2.5%. They also move little with the other two.
- **The pool never ran short of capital.** It never scaled a request down, and its mean gross exposure is 31%. So the pro rata rule had no effect.
- **Currencies are a small part.** Only the trend rule holds `EURUSD` and `USDJPY`. This unit says almost nothing about the FX market that the draw named.

## What it did without

- **Companies that failed.** A switch between two stocks chosen from a list of the largest companies of each past year would remove the main hindsight.
- **Delisted coins.** `fil-btc-trend-gate` already asks for a crypto history without survivorship, so this spec doesn't repeat it under `wanted`.
- **A paper trade.** A pool with `risks` can't be `live` yet, because the paper records are too short to size from.

## Literature issues opened

None. The sources above are reviewed in `docs/literature/`. Detzel and others (2021), the source of `fil-btc-trend-gate`, has the open issue #1064.

Each unit with the verdict "paper trade" gets a paper. #5281 holds this one's.
