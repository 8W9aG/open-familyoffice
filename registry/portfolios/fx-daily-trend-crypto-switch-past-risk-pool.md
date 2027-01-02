# A multi-asset trend rule, two crypto gates and a chip-stock switch, each sized from its own past risk, daily

Draw `draw-0102132313`: an explore draw for a daily portfolio in the FX market. It suggested four strategies and the `shared_pool` weighting, and this unit takes all five as drawn. This thesis was written before any test of this unit.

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
