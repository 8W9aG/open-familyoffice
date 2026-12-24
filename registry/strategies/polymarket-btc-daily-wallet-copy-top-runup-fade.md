# Fade a price run-up after the 20 most skilled wallets buy Polymarket's daily Bitcoin markets

Draw `draw-1224041807`: a revise draw for an hourly strategy in the prediction markets market. It revises `polymarket-btc-daily-wallet-copy-top-discount`. I wrote this thesis before any test.

## In brief

- **Claim:** Fading a 2c run-up after the 20 most skilled wallets buy Polymarket's daily Bitcoin markets earns more than bills.
- **Rule:** Each hour, buy the opposite side at 5c to 95c when the leaders' side trades 2c above their price, with 5% of capital.
- **Result:** Sharpe +1.40 and +61.1% a year, against bills' +4.0% a year, from 2025 to 2026, with a drawdown of 29.8%; rejected.

## The claim

The 20 most skilled wallets in Polymarket's daily Bitcoin up-or-down markets sometimes buy a side on net in the last hour. Its price can then jump 2c or more above what they paid. A taker who buys the opposite side then, and holds it to resolution, earns more than bills.

## What failed before, and what this changes

Every earlier member of this family tried to buy the leaders' own side, and each one failed:

- **The taker copy chased the move.** `polymarket-btc-daily-wallet-copy-top` lost 20.3% a year. In `papers/polymarket-wallet-copy/`, a follower breaks even at the leaders' own price and loses 7.0% an hour later (t = -3.6).
- **The maker copy suffered adverse selection.** `polymarket-btc-daily-wallet-copy-top-maker` rested a bid at the last price and lost 52.9% a year. Its bid filled mostly when news moved against the side.
- **The discount copies found no edge after a fall.** `polymarket-btc-daily-wallet-copy-top-discount` waited for a 2c fall below the leaders' price. It lost 19.4% a year. Its mean return per dollar was +2.1% (t = 0.4), within noise. `polymarket-btc-daily-wallet-copy-top-unexplained-discount` added a Bitcoin filter and still got +0.35% per dollar (t = 0.05).

This revision changes the direction and the trigger. Instead of buying the leaders' side after a 2c fall, it buys the opposite side after a 2c rise above the leaders' mean price.

In `polymarket-btc-daily-wallet-copy-top-discount`'s write-up, the post-test split showed a -5.3c (t = -2.3) payout gap on markets where the leaders' side rose 2c or more. The next hour's price move was -1.5c (t = -2.9). This rule tests whether fading that run-up survives taker costs, compounding, and the family's seven-trial deflated Sharpe ratio.

The ranking, the 20 wallets, the one-hour window, the 2c threshold, the price band, and the 5% stake stay as they were.

## The mechanism

Reichenbach and Walther (2026) find that skilled Polymarket traders persist, but copy-trading bots chase their public fills within seconds. By late 2025, delayed copy returns turned negative.

In Polymarket's daily Bitcoin markets, the top 20 wallets only break even at their own price. When copy-trading bots and momentum chasers pile into the same side, they can push the contract 2c or more above what the leaders paid. Because the market settles on Bitcoin's noon-to-noon price, crowding does not raise the true win probability. The opposite side then trades below fair value.

Who loses to it: late copy-traders and retail takers who chase skilled wallets' public fills after the price moves.

Why it may fail, known before this test:

- **The rise is mostly Bitcoin news.** If Bitcoin moved in the leaders' favour during the hour, a 2c rise is fair repricing rather than crowding. Fading it then buys a losing contract.
- **Costs and compounding.** The taker still pays the spread and Polymarket's fee at the next hour's trades. A small mean edge can disappear after costs and 5% compounding.
- **Hindsight.** The parent's write-up already printed the -5.3c split on the same 2025 to 2026 days. This family has now used those days six times. Even a positive backtest here carries hindsight and needs fresh markets after 18 December 2026 to be believed.

## The sources

- Reichenbach, F. and Walther, M. (2026), on market selection among Polymarket traders (`docs/literature/polymarket-market-selection.md`). They find that copy-trading alpha vanished within seconds by late 2025 and turned negative at longer delays. The family's specs give their data's end as 28 April 2026 and the paper's date as 4 December 2026. This spec does the same.
- The repo's paper `papers/polymarket-wallet-copy/`, for the ranking and the leaders' break-even record at their own price.
- The write-up of `polymarket-btc-daily-wallet-copy-top-discount`, for the post-test split that motivates this trial.

This run searched no web. It rests on the pages above only.

## What the dependency graph says

The graph (`registry/graphs/all.json`) has no edge into `POLYMARKET-BTC-DAILY` or `POLYMARKET-BTC-DAILY-WALLETS`, and no ticker report covers them. The rule uses no edge.

## The exact rule

Each hour, the rule reads each open market's trades up to then, with each taker's wallet. It also reads payouts of settled markets.

1. For each wallet, compute its return per dollar as a taker in each settled market, and the t-statistic of the mean. A wallet is eligible with at least `min_markets` = 25 settled markets.
2. Take the `top` = 20 eligible wallets with the highest t-statistic above 0. Ties go to the lower id.
3. For each open market, sum the net dollars those wallets paid in the last `window` = 1 hour: + for Up, - for Down. When the sum is above 0, the leaders' side is Up. When it is below 0, the leaders' side is Down.
4. Compute the leaders' price: the dollars those wallets paid for their side in the window, divided by the contracts of it they bought.
5. Check whether the leaders' side last traded at least `premium` = 2c above the leaders' price.
6. When it did, take the opposite side: Down when the leaders bought Up, or Up when the leaders bought Down. Buy that opposite side when its last price is from `low` = 5c to `high` = 95c. Spend `stake` = 5% of the bankroll, as a taker, at the trades of the next hour. Hold it to resolution. Buy each market at most once.

The 2c premium matches the parent's 2c discount. Costs set it, not a search: about a 1c spread, plus up to 0.25c in taker fees, with a small margin. Every other parameter matches the family. The test runs one set of parameters. The spec names the family `polymarket-btc-daily-wallet-copy-top`. The benchmark is cash.

## The result expected, and what refutes it

Expected: roughly 350 to 430 filled positions and a positive mean return per dollar before costs. I expect a verdict of rejected, because costs, compounding, and the seven-trial deflated Sharpe ratio threshold are hard to clear on a 21-month sample.

Refuted if the mean return per dollar staked is at or below 0. Also refuted if the bankroll earns at or below bills over the test.

## The test

I ran `scripts/backtest.py` on `polymarket-btc-daily-wallet-copy-top-runup-fade` and the other six members of `polymarket-btc-daily-wallet-copy-top` at `--as-of 2026-12-18T18:04:28+00:00`. The sample covers 643 days from 16 March 2025 to 18 December 2026, matching the rest of the family.

The contract replay fills each order as a taker at the trades of the next hour and holds it to settlement. Idle cash earns the three-month bill rate. The harness judges net returns after Polymarket's fees and United Kingdom tax. Every member of the family now counts seven trials. No earlier member changed verdict.

## The result

**Rejected.** The rule earned more than bills over the full sample, so the bankroll refutation condition did not trigger. Yet the harness rejected it on both multiple-testing checks, and the gain vanished after the source's sample end.

- **Headline numbers.** The strategy returned +131.3% in all, or +61.1% a year, against bills' +7.2% (+4.0% a year). The Sharpe ratio was +1.40, Sortino +2.91, volatility 36.7% a year, and max drawdown 29.8% (under the 50% cap).
- **Fills and active days.** The rule sent 1,549 orders and filled 433 of them at later trades, with zero early sales. Fees cost 1.50% of starting capital. Across 466 in-market days, the mean daily return was +0.190% (+/- 0.109%), with an in-market Sharpe ratio of +0.084.
- **Excess after costs and tax.** This check passed. The monthly Sharpe ratio over bills beat the benchmark by +0.2518 (one-sided p = 0.0990 over 22 months), with a mean daily excess of +0.118%.
- **Multiple testing.** Both family checks failed. Over the family's seven trials, the deflated Sharpe ratio fell to 0.474 against the 0.95 threshold (it was 0.968 as a lone trial). StepM also failed to reject zero alpha at 10% family-wise error. That matches the thesis warning about hindsight on a 21-month sample used seven times.
- **After the source.** Split at 28 April 2026, the end of Reichenbach and Walther's data, the whole edge came before the split. Before 2026-04-28 (409 days), the Sharpe ratio was +1.91 with +0.219% daily excess. After 2026-04-28 (234 days), the Sharpe ratio dropped to +0.19 with -0.004% daily excess.
- **Against the family.** Earlier followers of the top 20 wallets lost money or stayed within noise: `-top` (-20.2%/yr), `-top-maker` (-52.9%/yr), `-top-discount` (-19.4%/yr), `-top-unexplained-discount` (+12.4%/yr, Sharpe +0.40), `-consensus` (+7.9%/yr, Sharpe +0.61), and `-random` (-5.7%/yr). Fading the run-up beat all six in sample, but not after April 2026 and not after multiple-testing adjustment.
- **Warnings.** The sample covers no crisis windows and has a heavy lower tail (tail exponent 2.30 +/- 0.41).

## What it did without

- **An order book.** The replay fills takers at trades printed in the next hour rather than resting quotes at the decision.
- **On-chain counterparty blocks.** Data API fills show only the taker's wallet and lack block-level timestamps for second-by-second crowding.
- **A fresh sample.** The rule came from a post-test split of `polymarket-btc-daily-wallet-copy-top-discount` on the same 2025 to 2026 days. The sharp drop after April 2026 shows that the 2025 overshoot did not persist out of sample.

Under `wanted`, the spec asks for Polymarket's on-chain fills with both counterparties and block numbers.

## Literature

The thesis rests on `docs/literature/polymarket-market-selection.md` and `papers/polymarket-wallet-copy/`, both already in the repository. I read no new source and opened no literature issue.
