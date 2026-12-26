# A covered call while banks ease, with gold trend, under shrunk minimum variance

Draw `draw-1226205616`: an explore draw for a weekly portfolio in the options market. This thesis is committed before any test.

The draw suggested five strategies and `shrunk_min_variance` weighting. I use the weighting and one of the strategies, `covered-call-lending-standards`. I leave out the other four:

- `covered-call-near-high` holds the same S&P 500 with calls sold, so it adds no second source of return.
- `crypto-momentum-180d-correction-capped` and `ihe-post-drop-reversion` are rejected units.
- `ibkr-jpm-broker-vs-money-center-bank` holds one of two US financial stocks, which fall with the covered call when credit fails.

In their place I add one weekly rule from another market, `gold-dollar-trend-dxy`.

## The claim

Gold held on trend gives the gated covered call a second source of return with low correlation. With shrunk minimum-variance weights, the pair has a higher net Sharpe ratio than the better of the two rules alone, and a smaller maximum drawdown than the covered call alone.

## The mechanism

- **The covered call is paid for bearing falls in stocks.** It earns the stock premium and a premium for the call it sells, and it loses in each large fall (Israelov and Nielsen, 2015). Its gate moves it to bills when more banks tighten their loan standards.
- **Gold is paid for something else.** It pays no coupon, and it is priced in dollars. It gains when the dollar or real rates fall. `docs/tickers/GLD.md` gives it a beta to `SPY` near zero.
- **The two gates close for different reasons.** One reads a quarterly survey of banks, and the other reads the trends of the dollar and of gold. When banks tighten and the covered call is in bills, the gold rule can take the capital.
- **The weighting suits this pair.** Minimum variance reads no mean returns. Earlier portfolios here failed because it gave the capital to a quiet sleeve that earned little (`shrunk-min-variance`). Here neither sleeve is quiet, and both have earned about the same for their risk, so there is no such trap.
- **Who loses.** Nobody new. The members' own write-ups say who pays each premium. The portfolio claims only that the two risks offset each other.

**Against it.** A rule in bills has weight 0, and the other one then takes all of the capital. So the pair is diversified only while both gates are open. With one open, the portfolio has the full risk of one asset. The covered call was open for 52% of its test and the gold rule for 74% of its own, so I expect both to be open on about 40% of days. That is my estimate from the two shares, as if they were independent.

## The sources

- Jagannathan and Ma (2003), reviewed in `docs/literature/jagannathan-ma-constraints.md`: a long-only constraint on minimum variance acts like shrinkage.
- Ledoit and Wolf (2004), reviewed in `docs/literature/honey-shrunk-covariance.md`: the shrinkage target of the weighting.
- Israelov and Nielsen (2015), reviewed in `docs/literature/covered-calls-uncovered.md`: what a covered call earns.
- The members' write-ups, for the sources of each rule.

These are sources of the method or of one member. None tests this pair, so there is no source date to split the backtest at.

**Hindsight.** This is not a blind test. I chose the members with their records known: a Sharpe ratio of +0.60 for the covered call and +0.51 for the gold rule. I know that gold rose strongly from 2005 to 2011 and again from 2023. `docs/tickers/GLD.md` (data through 2026-12-10) also proposes gold as the hedge of a stock portfolio. I have not computed the correlation of the two rules, or any return of the pair. The deflated Sharpe ratio counts one trial, which is too few.

**Why this gold rule.** The family of `gold-dollar-trend` has six members. I take `gold-dollar-trend-dxy` because it holds only gold or bills. It is not the member with the highest Sharpe ratio. The others that beat it hold currencies too, or were fitted to its failures.

## What the dependency graph says

`docs/tickers/GLD.md`, section 4, says that the latest build has no usable edge into `GLD`. `CBOE-BXMD` has no report. The portfolio uses no edge.

## The exact rule

- Members: `covered-call-lending-standards` (quarterly) and `gold-dollar-trend-dxy` (weekly).
- `weighting: shrunk_min_variance`, `window: 252`. The window is the one that the option portfolios here already use. It is not tuned, and this draw tries no other value.
- A member in bills has weight 0. If both are in bills, the portfolio is in bills.
- No buffer, no leverage, and the harness's default venue, costs and tax.

## The result expected, and what refutes it

The gold rule's record starts in May 2005. Before that, the portfolio is the covered call alone. So its drawdown over the whole test can't be smaller than the covered call's 32%, which came from 1998 to 2002. The tests below therefore use the **shared span**: from the first day of the gold rule's own record. The Sharpe ratios are over bills.

Expected on the shared span: a Sharpe ratio from +0.60 to +0.85, a daily correlation between the members from 0 to +0.2, and more capital in the covered call than in gold while both are open.

Refuted if any of these is true on the shared span:

1. The portfolio's Sharpe ratio is at or below that of the better member alone.
2. Its Sharpe ratio is at or below that of the same two members in equal shares (`1/N`). Then the weighting adds nothing.
3. Its maximum drawdown is not smaller than that of the covered call alone.
4. The daily correlation of the two members, on days when both hold a position, is +0.3 or more. Then the mechanism is wrong.
