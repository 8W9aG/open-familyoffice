# Time Series Momentum

**Citation.** Tobias J. Moskowitz (Chicago Booth and NBER), Yao Hua Ooi (AQR Capital Management) and Lasse Heje Pedersen (AQR, NYU, Copenhagen Business School, NBER and CEPR). "Time series momentum". *Journal of Financial Economics* 104(2), 2012, pp. 228–250. [doi.org/10.1016/j.jfineco.2011.11.003](https://doi.org/10.1016/j.jfineco.2011.11.003). The journal details come from Crossref, and the published version is on [Pedersen's site](http://docs.lhpedersen.com/TimeSeriesMomentum.pdf). Two authors work at AQR, which runs trend-following funds. The futures data come "mainly" from Datastream, Bloomberg and the exchanges, and the positions of speculators and hedgers from the CFTC. AQR publishes the paper's monthly factors in its data library (#587). No code is shared.

**Status.** **Planned.** #652 would backtest the rule on the repo's free instruments, after #651 reviews the critique by Huang et al. (2020). No code in the repo uses the paper yet.

**Read.** Read on 2026-11-29 from the published version on Pedersen's site, 23 pages. I extracted its text and read Sections 1 to 4, and Section 5 on speculators and hedgers more quickly, in the source's own text. The tables came through as columns of numbers, so I have their figures where the text quotes them. I didn't see the figures.

## Summary

**Claim.** In each of 58 liquid futures contracts, across equity indices, currencies, commodities and government bonds, the past 12 months' excess return predicts the next month's. The persistence lasts up to 12 months and partly reverses after that. A diversified, volatility-scaled portfolio of these trend positions has a gross Sharpe ratio above 1. It has little exposure to standard factors, and its best returns come in extreme markets.

**Method.**

- **The data.** 24 commodities, 12 currency pairs from 9 currencies, 9 developed equity indices and 13 developed government bonds. Each return comes from the most liquid contract, usually the nearest or the next to expire, compounded across rolls. The sample runs from 1965 to 2009, and the main tests start in 1985, when enough contracts trade.
- **The signal.** The sign of the contract's excess return over the past $k$ months. The main case is $k = 12$, held for $h = 1$ month.
- **Sizing.** Each position is scaled to an ex ante annual volatility of 40%: $r^{TSMOM}_{t,t+1} = \mathrm{sign}(r_{t-12,t}) \cdot (40\%/\sigma_t)\, r_{t,t+1}$. Here $\sigma_t$ comes from an exponentially weighted average of past daily squared returns, with a centre of mass of 60 days. The diversified factor weights all contracts equally, and has about 12% annual volatility.
- **The tests.** Pooled regressions of each contract's scaled return on its own lagged sign or return, with t-statistics clustered by month. The diversified factor is regressed on passive benchmarks and standard factors. Out of sample, it is tested on 1966 to 1985.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Every one of the 58 contracts, 12-month rule, 1985–2009 (Fig. 2) | gross Sharpe ratio | positive |
| Diversified TSMOM factor, 1985–2009 | gross Sharpe ratio | above 1 |
| The same, against the equity market | Sharpe ratio, multiple | about 2.5 times |
| Diversified factor, 1966–1985 | annual Sharpe ratio | 1.1 |
| Illiquidity and a contract's Sharpe ratio | correlation | −0.16 |
| The persistence | horizon | 1 to 12 months, then a partial reversal |

The factor lost sharply in March to May 2009, as the crisis ended, after large gains in late 2008.

## Where the claims go beyond the evidence

**No costs.** Every Sharpe ratio is gross, as Figure 2's title says. The rule trades each month, and the 40% volatility target levers low-volatility contracts such as short bond futures many times. The paper charges neither trading costs nor financing.

**A pooled regression.** The predictability test pools 58 contracts and clusters the errors by month. That allows for common shocks within a month, but each contract's own evidence is weaker than the pooled t-statistic suggests. Huang, Li, Wang and Zhou (2020) argue this, by #408's account. This page doesn't review them, and #651 does.

**The 40% scale and the 60-day window are choices.** The authors call the 40% "inconsequential", which holds for the Sharpe ratio, since every position scales together. The 60-day centre of mass, the 12-month lookback and the one-month hold are also choices. The paper shows other lookbacks and holds, in its Figure 1 and Table 2. So each variant that a backtest here tries is one more trial.

**Credit.** The authors test out of sample on 1966 to 1985, at a referee's request, and get a Sharpe ratio of 1.1. They show each contract separately, and report the losses at the end of the crisis.

## Use in this repo

**ETFs and free data in place of 58 futures (point 2, #221, #242).** The paper's breadth matters: its diversified Sharpe ratio comes from 58 contracts with low correlations. The registry's free instruments give about 12, which #652 lists:

- **Equity and bond ETFs:** SPY, QQQ, IWM, EEM, TLT and HYG.
- **FX:** EURUSD and USDJPY.
- **Commodities:** Yahoo's continuous futures, CL, GC, HG and SI.

Three things change against the paper:

- **Fewer, more correlated markets.** Four US equity funds move together, so the effective number of bets is smaller than 12. A diversified Sharpe ratio falls roughly with the square root of the effective number of independent bets. That is the fundamental law that `expected-returns-ilmanen.md` cites, applied here by me.
- **Rolls.** The paper compounds the traded contract's returns across rolls. Yahoo's continuous futures splice contracts at an unstated day (#464, `goldman-roll.md`), so a 12-month return across a roll includes the gap between contracts. That can flip the signal's sign in a market in contango.
- **Leverage.** A 40% target on TLT, which moves about 15% a year, needs about 2.7 times capital. ETFs need margin for that, and the IBKR model charges a 1.5% spread on the loan (#554). Futures need far less cash. #391 would add a futures venue.

**The critique (point 3, #651).** By #408's account, Huang et al. (2020) argue that the pooled evidence overstates each contract's own predictability. This page doesn't review them. #651 does, and #652 is blocked until then.

**Against Carver and Clenow (point 4).** Both build trend systems on futures, and both report results close to this paper's:

- **Carver** (`advanced-futures-trading-strategies.md`) blends six trend speeds, with a Sharpe ratio of 1.14 on about 100 instruments. His trend is "long skew", which agrees with this paper's best returns in extreme markets.
- **Clenow** (`trading-evolved.md`) uses moving-average filters and breakouts on about 40 US futures, sized by 40-day volatility.

This paper's rule is the simplest of the three: one signal, one lookback and one sizing rule. That makes it the best first test, because it has the fewest choices to count as trials.

**Benchmark (#261).** The rule is long or short each month, so its market beta varies around 0. The verdict's comparison with buy-and-hold is the market-neutral question again (`docs/soundness.md`, decision 6). The paper's own benchmark is a diversified passive long portfolio at the same volatility.
