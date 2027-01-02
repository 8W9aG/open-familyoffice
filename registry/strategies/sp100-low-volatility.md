# The calmest third of the S&P 100

Draw `draw-0102144143`: an explore draw for a monthly strategy in the equities market. This thesis is committed before any test.

## In brief

- **Claim:** The S&P 100 members that varied least over three years earn more for their risk than all members in equal shares.
- **Rule:** At the start of each month, hold the 33 members with the lowest three-year volatility in equal shares.
- **Result:** Sharpe +0.80 against buy and hold's +0.97 from 2009 to 2026, with a drawdown of 33% against 36%; candidate.

## The claim

The S&P 100 members whose daily returns varied least over the last three years earn a higher return for their risk than all members held in equal shares, after costs. They need not earn a higher return.

## The mechanism

- **Benchmarks.** A fund manager who is judged against an index, and who can't borrow, gains nothing from a calm stock: it adds tracking error and no return above the index. So managers leave calm stocks too cheap for their risk (Baker, Bradley and Wurgler, 2011).
- **Limits on borrowing.** An investor who wants more return and can't borrow buys riskier stocks instead, which makes those too dear.
- **Lottery demand.** Some buyers pay too much for a stock that may jump.

The losers are the holders of volatile stocks, who accept a lower return for each unit of risk.

Three things could remove the edge here. The source's data ends in 2006, and low-volatility funds have drawn much money since 2011. Calm stocks are often utilities, staples and health care, so they lose when bond yields jump, as in 2022. And the most volatile members of this index since 2009 include the large technology companies, which led the market.

## The sources

- **Main source:** Blitz and van Vliet (2007), *The Volatility Effect*, `docs/literature/the-volatility-effect.md`. It sorts stocks each month on their volatility over the last three years. Its data runs from 1986 to 2006, and it was published in fall 2007. So the whole test here is after the source. The review read the abstract and summaries, not the full paper.
- Baker, Bradley and Wurgler (2011), `docs/literature/benchmarks-limits-to-arbitrage-low-vol.md`, for the mechanism.
- Blitz, van Vliet and Baltussen (2020), `docs/literature/volatility-effect-revisited.md`. It says that the effect lasts, and that a narrow, rigid low-volatility index can become crowded.

No strategy in the registry ranks the S&P 100 on volatility. The `splv-*` strategies hold the fund `SPLV`, and the ranks on volatility here are on commodities and coins.

## What the dependency graph says

The rule ranks the members on their own past prices. It uses no edge of the graph, and the draw suggested none. I didn't read the 157 members' reports, so I don't say whether an edge agrees with the thesis.

## The exact rule

- **Universe:** the `sp100` basket. A ticker can be held only while it is a member of the index as known then.
- **Score:** 1 over the volatility of the daily price returns of the last 756 bars, about three years. A member with a shorter history has no score.
- **Holding:** the 33 highest scores, about a third of the index, long, in equal shares. The rule acts at the start of each month.
- **Parameters:** `window: 756`, from the source, and `holdings: 33`. The source holds a tenth, which here would be ten stocks. A third keeps the risk of one company small, and `share-count-shrink-sp100` uses the same number. Both are fixed before the test, and no other value will be tried in this PR.
- **Benchmarks:** the harness's own, buy and hold and 1/N of the universe.

## The result expected, and what refutes it

I expect a Sharpe ratio above that of 1/N, with a lower volatility, a smaller drawdown and a return a year that is equal or a little lower. Few members change place in a three-year ranking each month, so costs should be small. The verdict also asks for more return than the benchmark after costs and tax, and a calm book held without leverage may fail that check even if the claim holds.

The thesis is refuted if either of these is true:

- The Sharpe ratio, net of costs, is at or below that of 1/N.
- The volatility isn't below that of 1/N, so the past doesn't rank future risk.

## The result

The test is `scripts/backtest.py sp100-low-volatility`, from 2009-01-05 to 2026-12-31 (4,527 days). It starts in 2009 because the index's history does. The returns, Sharpe ratios and drawdowns are net of costs and before UK tax. Dividends are net of the tax withheld at source.

**Verdict label: candidate.** The DSR is 1.000 over 1 trial, against the level of 0.95. Three checks fail. StepM does not reject an alpha of zero. The monthly Sharpe ratio after tax is 0.06 below buy and hold's (one-sided p = 0.87). And the strategy does not qualify for the shared pool.

| Measure | The rule | Buy and hold | 1/N |
| --- | --- | --- | --- |
| Return a year | +10.9% | +18.2% | +14.3% |
| Volatility | 13.9% | 19.1% | not recorded |
| Sharpe ratio | +0.80 | +0.97 | +0.80 |
| Maximum drawdown | 33.0% | 36.2% | 38.1% |

- **Costs are small.** They take 2% of the Sharpe ratio before costs, because less than one of the 33 stocks changes in a mean month.
- **After the source.** All of the test is after the source's data ends in 2006. Over that time the mean excess over buy and hold is −0.029% a day, so the harness's check after the source fails.
- **Known factors explain it.** On the five Fama and French factors and momentum, the alpha is −0.5% a year with a standard error of 1.7%. The book loads on profitable firms (+0.33) and on firms that invest little (+0.37).

### Against the members known on each date

Both benchmarks above buy from the full basket, which has companies that joined the index later because they had grown. So they carry hindsight, and the rule does not. I therefore measured the rule against all members known at the start of each month, in equal shares. This check was made after the test. It is before costs and tax, on 216 months, and its monthly returns for the calm third have a correlation of 0.998 with the record's.

| Group, before costs | Return a year | Volatility | Sharpe ratio | Maximum drawdown, by month |
| --- | --- | --- | --- | --- |
| Calmest 33 | +11.8% | 12.1% | +0.99 | 18.8% |
| Middle | +14.0% | 16.1% | +0.90 | 26.5% |
| Most volatile 33 | +17.8% | 21.9% | +0.86 | 29.9% |
| All members | +14.8% | 15.4% | +0.98 | 22.6% |

These Sharpe ratios leave out the bill rate, so compare them only with each other.

- **Past volatility ranks future volatility.** The order of the three groups held: 12%, 16% and 22%.
- **The Sharpe ratios fall from calm to volatile, but not by enough to show an edge.** The calm third's is 0.01 above that of all members. A bootstrap with blocks of 12 months gives a 90% range of −0.17 to +0.19 for that gap.
- **The return was lower.** The calm third earned 0.26% a month less than all members (t = −1.5).
- **The gap changed with the market.** The calm third had the better Sharpe ratio from 2009 to 2014 (1.33 against 1.18) and from 2015 to 2020 (0.82 against 0.75). From 2021 to 2026 it had the worse one (0.85 against 0.99). In 2023 it returned 3.5%, against 20.4% for all members. In 2022, when bond yields jumped, it lost 1.4%, against 11.0%. So the loss that I feared from yields did not come.

## Did the thesis hold?

**It is not supported.** Neither condition that I set for a refutation is met, but the first only by rounding. The Sharpe ratio is level with that of 1/N: the gap is 0.0002, which is no evidence of an edge. The fairer comparison with the members known on each date gives the same answer. Half of the thesis held: past volatility does rank future risk. But each unit of risk paid about the same in the calm third as in the whole index. A holder gets a smaller drawdown and gives up return in proportion.

The S&P 100 is a hard place to find the effect. It holds only very large companies, and the source's sorts run over whole markets, where the most volatile stocks are often small.

## What it did without

- **Members that were delisted.** On 2009-01-05 only 89 of about 100 members have prices here. If the missing ones were volatile and failed, the volatile third and the 1/N of all members look better than they were.
- **The full paper.** The review read the abstract and summaries, so the source's exact deciles were not compared.
- **Spin-offs.** The score reads price returns. A spin-off or a large dividend looks like a fall on its day, which raises the volatility a little.

No literature issue was opened, because `docs/literature/` already covers all three sources.
