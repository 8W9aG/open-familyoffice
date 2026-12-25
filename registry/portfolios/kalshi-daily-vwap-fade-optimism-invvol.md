# Fade a day's volume-weighted Kalshi move and sell yes to takers' optimism as a maker, under inverse-volatility weights

Draw `draw-1216143713`: a revise draw for a daily portfolio in the prediction markets market, on `kalshi-daily-fade-optimism-equal`. This thesis is committed before any test. It is a new trial in the parent's line of work, and the parent's result stays published. Portfolios have no `family` field (`units.Portfolio`), so the spec names the parent in its description, as the earlier revisions do. The line has 4 trials with this one: `kalshi-daily-fade-follow-invvol`, `kalshi-daily-fade-optimism-equal`, `kalshi-daily-fade-optimism-far-favourites-invvol`, and this portfolio.

## In brief

- **Claim:** Inverse-volatility weights on a Kalshi fade of volume-weighted moves and a maker rule against takers' optimism beat the parent and the best member.
- **Rule:** Hold the two daily rules as sleeves of one bankroll, each weighted by the inverse of its last 250 days' volatility, set again each day.
- **Result:** Sharpe +0.34 and +4.9% a year, against bills' +3.7% a year, from 2021 to 2026, with a drawdown of 4.0%; rejected.

## What failed, and what this revision changes

`kalshi-daily-fade-optimism-equal` held `kalshi-daily-reversal`, `kalshi-macro-yes-optimism-maker` and `kalshi-gdp-favourites`, with a third of the bankroll each. Its write-up found a Sharpe ratio over cash of +0.31. The records were run again on 2026-12-16 under the current protocol, and its record now gives these numbers, from 2 July 2021 to 16 December 2026:

| Unit | Return a year | Volatility | Sharpe over cash |
| --- | --- | --- | --- |
| `kalshi-daily-fade-optimism-equal` | +3.7% | 3.8% | +0.01 |
| `kalshi-daily-reversal` | +2.7% | 9.0% | −0.07 |
| `kalshi-macro-yes-optimism-maker` | +4.4% | 6.0% | +0.14 |
| `kalshi-gdp-favourites` | +3.6% | 2.3% | −0.05 |

Bills returned about 3.7% a year. So three things failed:

1. **The fade sleeve lost to cash, and it took most of the risk.** `kalshi-daily-reversal` reads a day's move from single trades. Its write-up found that it took three quarters of the portfolio's risk under equal capital, because it is the most volatile sleeve.
2. **The GDP sleeve added nothing.** It held a contract on 23% of the days, and its excess over cash was below 0. A third of the bankroll sat in bills for most of the period.
3. **The mix was below its best member.** The portfolio's Sharpe ratio over cash, +0.01, is below the maker rule's +0.14.

This revision makes one change for each cause:

1. **The fade sleeve is `kalshi-daily-vwap-reversal`, in place of `kalshi-daily-reversal`.** It is the fade rule's own revision, in the same family. It reads a day's move from the volume-weighted price of days with 100 contracts or more, not from single trades, so one small trade can't start a bet. This choice reads the two rules' recorded results (+0.51 against −0.07), so it carries hindsight: see "The result expected" below.
2. **The GDP sleeve goes.** The portfolio holds two daily rules that both bet against takers in Fed, CPI and payrolls markets. The choice to drop it reads its exposure and its sign, not a search over other sleeves.
3. **The weights are inverse-volatility weights over the last 250 days,** set again each day. So each sleeve takes about the same risk, and the more volatile sleeve doesn't take most of it.

`kalshi-macro-yes-optimism-maker` stays.

## The claim

Inverse-volatility weights on a daily fade of Kalshi's volume-weighted moves and a daily maker rule that sells yes to takers' optimism give a Sharpe ratio over cash above the parent's, and above that of the best member alone.

## The mechanism

Both rules take the other side of takers' errors in Kalshi's macro markets:

- **`kalshi-daily-vwap-reversal`** buys against a day's move of 10c or more in the volume-weighted yes price, in Fed, CPI and payrolls markets that close within 30 days. Its premise is that traders overreact to a day's news (Sung et al. 2019).
- **`kalshi-macro-yes-optimism-maker`** bids for no in mid-priced (30c to 70c) Fed, CPI, payrolls and GDP markets, at the last no price, as a maker. Its premise is that Kalshi's takers buy yes more often than yes settles, so the makers who sell yes to them earn a YES-optimism tax (Bartlett and O'Hara 2026).

The two errors are different. The fade rule acts after a large move, and the maker rule acts at mid prices on most days. In the parent's run, the correlation of the fade rule's daily excess returns and the maker rule's was +0.11. With a low correlation, a mix has a lower volatility than its members.

Who loses: the takers whose errors the rules bet against. These are traders who overreact to a day's news, and takers who buy yes because they want an event to happen.

## The sources

- Sung et al. (2019) and Bürgi, Deng and Whelan (2025), reviewed in `docs/literature/kalshi-makers-takers.md`, and Bartlett and O'Hara (2026), which `kalshi-macro-yes-optimism-maker` cites (#1782).
- The inverse-volatility weights are a rule of this repo's harness, not a claim of a source. The spec has no `source`, so the run has no split at a source's date.
- The members' own recorded runs (`backtests/<id>.json`), from 2 July 2021 to 16 December 2026:

| Member | Return a year | Volatility | Sharpe over cash | Time in market |
| --- | --- | --- | --- | --- |
| `kalshi-daily-vwap-reversal` | +5.9% | 4.6% | +0.51 | 58% |
| `kalshi-macro-yes-optimism-maker` | +4.4% | 6.0% | +0.14 | 98% |

Each member is rejected alone.

## What the dependency graph says

The members trade Kalshi contracts, which are not series in the dependency graph, and no ticker report covers them. So the thesis uses no graph edge.

## The exact rule

- Strategies: `kalshi-daily-vwap-reversal` and `kalshi-macro-yes-optimism-maker`. Each is run alone with its own parameters, on its own series, by the contract replay.
- Each sleeve is a share of one bankroll. A sleeve's stakes are its rule's stakes, as shares of the sleeve. A sleeve's idle cash earns the three-month bill rate.
- Weighting: `inverse_volatility`, with a window of 250 daily returns.
- Rebalance: each day, the finest horizon of the members.
- Benchmark: cash, the three-month bill rate.

## The result expected, and what refutes it

Expected: the members' excess returns over cash are about +2.2% and +0.7% a year, with volatilities of about 4.6% and 6.0%. Inverse-volatility weights give about 57% to the fade sleeve and 43% to the maker sleeve. That gives an excess of about +1.5% a year. With a correlation of about +0.1, the volatility is about 3.9% a year, and the Sharpe ratio over cash is about +0.40. That is far above the parent's +0.01, but below the fade member's +0.51. The maker sleeve's Sharpe ratio is too low for the mix to beat the fade sleeve alone unless the correlation is below 0.

So the most likely result is that the first half of the claim holds and the second half does not, and the verdict is `rejected`: one trial can't give a deflated Sharpe ratio near 0.95 with a Sharpe ratio near +0.4 over five years.

- The revision held if the Sharpe ratio over cash is above +0.01, the parent's, and the excess over cash after costs and tax is above 0.
- The mix held if the Sharpe ratio over cash is above +0.51, the fade member's. At or below it, the mix adds nothing to the best member alone.
- The hindsight: the fade sleeve was chosen after its record was known. The whole line of 4 portfolios is the count of trials that a fair deflated Sharpe ratio would use, not the 1 trial that the harness counts.

## The result

The test: `scripts/backtest_portfolios.py --betting kalshi-daily-vwap-fade-optimism-invvol --store <folder>`, one run, through the contract-portfolio harness. The store was a copy of the store that the protocol rerun of 2026-12-16 used for the Kalshi portfolios (the stored Kalshi pulls and FRED's three-month bill rate, DTB3). The run has 1,994 daily periods, from 2 July 2021 to 16 December 2026, and 538 bets in all. Each sleeve's returns in the run agree with its own record: +5.9% a year for the fade sleeve and +4.4% a year for the maker sleeve.

| | Sharpe over cash | Weight at the end | Share of the portfolio's risk |
| --- | --- | --- | --- |
| The portfolio | +0.29 | | |
| `kalshi-daily-vwap-reversal` | +0.51 | 56% | 50% |
| `kalshi-macro-yes-optimism-maker` | +0.14 | 44% | 50% |

The portfolio returned +4.77% a year against bills' +3.74%, an excess of +1.0% a year. Its volatility was 3.8% a year and its drawdown 4.0%. The correlation of the two sleeves' daily excess returns was +0.07. Its verdict is **rejected**:

- The deflated Sharpe ratio is 0.75, below the level of 0.95, over 1 trial.
- StepM does not reject a zero alpha at a family-wise error of 10%.
- The excess over cash after costs and tax is above 0, and the check passes.
- The drawdown check passes: 4.0%, under the cap of 50%.
- The position check passes: it placed 538 bets.

**The revision held.** The Sharpe ratio over cash changed from the parent's +0.01 to +0.29, and the excess over cash from about 0 to +1.0% a year. The inverse-volatility weights did what they were for: each sleeve took half of the risk, where the parent's fade sleeve took three quarters.

**The mix did not hold.** The Sharpe ratio over cash, +0.29, is below the fade sleeve's +0.51 alone. The maker sleeve's Sharpe ratio is too low: half of the risk on it costs more Sharpe ratio than the low correlation gives back. So the thesis's second half is refuted, as the thesis expected.

**Below the expected numbers.** The volatility, 3.8% a year, is close to the expected 3.9%. But the excess, +1.0% a year, is below the expected +1.5%, so the Sharpe ratio is below the expected +0.40. The return is about 0.5% a year below the mean of the sleeves' returns at the end weights. This run does not show the cause. The weights change each day, and the first 250 days have no full window.

**The hindsight.** The fade sleeve was chosen after its record was known, and the line has 4 trials. The harness counts 1 trial, so the deflated Sharpe ratio of 0.75 is too high. Over 4 trials it would be lower, and the verdict would not change.

## What it had to do without

- **A source date.** No `source`, so there is no split after a source's date.
- **A family count.** A portfolio spec has no `family` field (#1554), so the deflated Sharpe ratio counts 1 trial, not the line's 4.
- **Order books.** Each member reads last trades, not quotes. The fade rule fills at a later taker trade on its side, and the maker rule fills only when a taker trades through its bid. Many orders find no fill, so each sleeve holds less than its rule asks. See `wanted` in the spec.

## Literature issues

None opened. Sung et al. (2019) has #1743, and Bartlett and O'Hara (2026) has #1782. Bürgi, Deng and Whelan (2025) is reviewed in `docs/literature/`.
