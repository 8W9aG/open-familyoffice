# REITs at half risk, and at full risk for a week after a fall that bonds don't share, hourly

Draw `draw-0102152256`: a revise draw for an hourly strategy in the real estate market. It revises `vnq-late-selloff-rebound-hourly`, and it is trial 6 in the family of `etf-rod-intraday-momentum`. This thesis was written before any test.

## What failed in `vnq-late-selloff-rebound-hourly`

It bought `VNQ` for five sessions after a day's fall of more than 2% by 15:30, and held bills at other times. It is `rejected`. Each fault has a change here:

| Fault | Change |
| --- | --- |
| It held bills for 79% of the hours, so it gave up most of the premium of REITs | Hold `VNQ` always, at half risk, and go to full risk after the signal |
| A fixed line of 2% put most signals in crises, at full size | Measure the fall in units of the month's volatility, and hold at a constant volatility |
| It could not tell forced selling from news, so it bought falls that went on | Ask two bond markets whether there was news |

Two later revisions tried to tell forced selling from news. `vnq-lags-spy-selloff-switch-hourly` compared the fall with the one in `SPY`, and falls in REITs alone were often news about credit. `vnq-quiet-fall-exit-hourly` read the volume of the fall, and volume did not separate the two. Neither asked the markets that price credit and rates.

The write-ups of the family advise against another price rule before the assets of the leveraged funds (`DRN` and `DRV`) are registered. Those assets are still not registered, and this run was unattended, so it could not add them. The draw asks for a revision, so this one adds information that no member has read, and not another line or holding time on the same price.

## The claim

When `VNQ` falls by more than one standard deviation by 15:30, and neither high-yield bonds (`HYG`) nor long Treasuries (`TLT`) fall by as much on their own scale, more of the fall is price pressure, and it comes back over the next five sessions. So holding `VNQ` at twice the risk in those sessions gives a higher Sharpe ratio after costs than holding it at a constant risk.

## The mechanism

- **What moves REITs.** News about REITs is mostly news about rents and credit, or about the rate that discounts the rents. The first should reach high-yield bonds the same day, and the second long Treasuries. A fall that neither shares has less news in it.
- **Who sells.** Daily-reset leveraged funds, dealers who are short options, and funds that meet redemptions must sell after a fall, whatever the price.
- **Who buys.** This rule does, and asks for the rebound as its pay. Forced sellers lose it.
- **Why hold `VNQ` at other times.** The premium of REITs is most of what any rule on `VNQ` has earned here. The rule shouldn't need the signal to earn it.
- **Why it may fail.** A fall that bonds don't share can be news about property alone, such as rents, supply or tax. Then it may go on. Or all falls come back alike, and the bonds add nothing.

## The sources

- **Lehmann (1990)**, `docs/literature/weekly-reversal-lehmann.md`: weekly reversal in single stocks, read as the price of liquidity.
- **Campbell, Grossman and Wang (1993)**, `docs/literature/review-4118.md`: buyers who take the other side of sellers with no news are paid by a rebound, and a fall on public news has none.
- **Harvey et al. (2018)**, `docs/literature/impact-of-volatility-targeting.md`, for the constant volatility.
- **Baltussen, Da, Lammers and Martens (2021)**, the family's source, for the forced trades at the close. Issue #1070 asks for its review.

None of them tests this rule. This run read no paper.

**What was known before the test.** The rule carries hindsight, so the spec sets `sample_end: 2026-12-30`, the last day of the records that shaped it, and no later span is left to test:

- After falls of more than one standard deviation in a session, `VNQ` earned 0.51% in five sessions when the volume was ordinary, and 0.16% when it was heavy, against 0.14% after any session (`vnq-quiet-fall-exit-hourly`). So I expect a rebound after falls in general, and a rule that adds after any fall could gain from that alone. **The test of the claim is therefore the difference between falls that bonds don't share and falls that they do.**
- `vnq-vol-target-hourly` holds `VNQ` at the same constant volatility, and its Sharpe ratio is +0.49 against +0.31 for `VNQ`. So this rule can beat `VNQ` by its size alone.
- I did not look at the returns of `VNQ` after falls split by `HYG` or `TLT` before I wrote this.

## What the dependency graph says

The latest build has no usable edge for `VNQ` (`docs/tickers/VNQ.md`, section 4). The report gives a daily autocorrelation of −0.157 at a lag of one day, which agrees with a rebound. The rule uses no edge.

## The exact rule

- **Ticker:** `VNQ`, on the hourly bars of Alpha Vantage, seven a session. It reads `HYG` and `TLT` on the same bars, and never holds them.
- **When it looks:** at the 15:30 bar, New York time. The newest closed bar ends at 15:30, and six bars before it is the previous 16:00 close. The order fills at that day's 16:00 close.
- **The fall:** the total return of `VNQ` over 6 bars, over the standard deviation of its last 147 one-bar total returns (21 sessions), is below −2.45. Six independent bars have a standard deviation of √6 ≈ 2.45 bars, so this is one standard deviation of the day so far.
- **Not shared:** the same ratio is at or above −2.45 for `HYG`, and also for `TLT`.
- **The add:** full risk for 35 bars (five sessions) after the signal. A new signal in that time starts the count again.
- **Full risk:** the share that gives `VNQ` a volatility of 12% a year on its last 35 bars, at most 1, kept while the target is within 25% of it. These three values are those of `vnq-vol-target-hourly`.
- **Half risk:** at all other times, half of that share. Three-month Treasury bills hold the rest.
- **Benchmark:** `VNQ` bought and held.
- **Start:** `HYG` has traded since April 2007, so the run starts a month after that.
- **A limit of the grammar:** `ticker()` reads the price of a fund without its dividends. `HYG` and `TLT` go ex-dividend once a month, and `HYG` then opens about 0.4% lower. Some falls on those days can read as shared, so the rule can miss an add. The write-up counts them.
- I run this one version only.

## The result expected, and what refutes it

Expected: full risk on 15% to 30% of the hours, a Sharpe ratio a little above that of `vnq-vol-target-hourly` over the same span, and a drawdown below 25%.

Refuted if either of these is true:

- The Sharpe ratio after costs is at or below that of `vnq-vol-target-hourly` over the same span. Then the add has no value, whatever the verdict against `VNQ`.
- `VNQ` earned no more in the five sessions after falls that bonds don't share than after falls that they do. Then the two bond markets don't separate pressure from news.
