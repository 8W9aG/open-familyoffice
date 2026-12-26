# Lean hogs against live cattle from a stretch of their ratio to its return to the mean, hourly

Draw `draw-1226104743`: an explore draw (`strategies`, `futures`, `hourly`). The draw suggested the tickers `6E`, `MGC`, `HE`, `CT` and `HO`. This unit uses `HE` from that list and adds `LE`, which trades on the same exchange in the same hours. This thesis is committed before any test.

## In brief

- **Claim:** When lean hogs move far from their recent price against live cattle, the ratio returns to its mean within weeks.
- **Rule:** Hold the cheap one of HE and LE long and the dear one short from a stretch of two standard deviations until the ratio is back at its mean, else bills.
- **Result:** Return −2.9% a year against bills' +4.1% from 2024 to 2026, Sharpe −0.44, with a drawdown of 20%; rejected.

## The claim

When the price of lean hog futures (`HE`) moves far from its recent level against live cattle futures (`LE`), it comes back within weeks. So a pair that holds the cheap one long and the dear one short, from the stretch to the return to the mean, earns more than bills after costs.

## The mechanism

Pork and beef are substitutes for a shopper, a retailer and a restaurant. When one grows dear against the other, some demand moves to the cheap one, and that pulls the ratio back. The same funds trade both futures, so a rush into one of them can also push the ratio past what supply explains. The losers are the traders who pay for speed in one market during such a rush, and the pair is paid for taking the other side.

The mechanism is weak on this horizon. The herds of hogs and cattle move on cycles of different lengths, so a stretch can be news about supply that doesn't reverse. Each front contract also has its own season. No source in this repo tests the pair, and the substitution argument is reasoning, not a finding.

## The sources

- Gatev, Goetzmann and Rouwenhorst (2006), `docs/literature/pairs-trading.md`: open a pair at two standard deviations and close it when the prices cross again. The repo's page read the working paper, whose sample ends in 1997. The journal version was published in 2006. They traded stocks, not futures, and they chose pairs by past closeness, which this unit doesn't do.
- `gold-silver-ratio-hourly-close-at-mean` (this registry): the same rule on GLD and SLV. It was rejected, with a Sharpe ratio of −0.69 over 20 years. So the prior for this rule is poor. Metals are one trade on the dollar and rates, and meats are not, so this is a separate family.
- `crack-spread-fade-ho-cl-daily` (this registry): a fade of another commodity spread, also rejected. This is a second reason for a poor prior.
- `docs/tickers/HE.md` (`data_through: 2026-12-22`): it gives the faults of the data, the roll jumps and the thin front month before an expiry. It doesn't suggest this rule. Its section 4 finds that hogs' daily returns continue at a lag of one day (0.087), which works against a fast fade. I read it before writing this thesis.

No new source was read. This run is unattended, so it read no external page.

## What the dependency graph says

`docs/tickers/HE.md` says that the latest build has no usable edge for `HE`. `LE` has no report. `registry/graphs/suggested-edges.json` has no edge for either. The rule uses no edge.

## The exact rule

- **Tickers:** `HE` and `LE`. Each hour, read the z-score of `HE`/`LE` over the last 120 hourly bars. The day session has about five or six bars, so this is about four to five weeks.
- **Open:** when the z-score is more than 2 from 0, hold the cheap future long and the dear one short, each half of the book.
- **Close:** when the z-score is back at 0, or when 120 bars pass with no new stretch. Otherwise hold bills.
- **One expression** gives the legs opposite signs. On `HE` it reads 1 − `HE`/`LE`, and on `LE` it reads `HE`/`LE` − 1.
- **Buffer:** 0.10 of a held weight, so that drift alone doesn't trade each hour.
- **Parameters:** `window: 120`, `open: 2`, `close: 0`, `hold: 120`, `buffer: 0.10`. The lines are the source's, and the window follows `gold-silver-ratio-hourly-close-at-mean`'s four weeks. None was tuned. This is the first trial of a new family.
- **Benchmark:** bills (`DTB3`), because the pair holds no net exposure.
- **Costs:** the harness's, with each future's spread estimated from hourly ranges (#1175).

## The result expected, and what refutes it

- **Expected:** 10 to 20 pairs a year, a mean return above 0 before costs, and a small net Sharpe ratio.
- **Refuted** if the net Sharpe ratio is not above 0, or if the pairs earn nothing on average before costs.
- Yahoo keeps about 730 days of hourly bars, too few to pass the deflated Sharpe ratio (#1360). So a pass of the other checks would be a reason to get longer data, not a result.

## The test

`uv run python scripts/backtest.py hog-cattle-ratio-fade-hourly`, on Yahoo's hourly bars of `HE=F` and `LE=F`, with the harness's range-estimated spreads and IBKR's fees. The record covers 3,287 periods, from 2024-09-16 to 2026-12-24. There was one run, so the ledger has one trial.

## The result

**Rejected.** From `backtests/hog-cattle-ratio-fade-hourly.json`: a return of −2.9% a year against bills' +4.1%, a Sharpe ratio of −0.44 and a drawdown of 20.1%. The deflated Sharpe ratio is 0.252 against the level of 0.95. StepM doesn't reject zero, and the excess after costs is below zero. These returns are net of costs and before tax, because the tax rules here don't cover short positions. The book was in the market for 70% of the periods, in 27 spells.

**The thesis did not hold.** It named two results that would refute it, and the first came: the net Sharpe ratio is not above 0. Costs took 15.3% of capital in 2.3 years.

**There is no clear edge before costs either.** I computed this outside the harness, from the same adjusted bars, with the fill one bar after the signal. On the 2,010 bars that both futures share, the book earned +0.2 bp a bar, with `t` +0.25. That can't be told from zero, so the sample can't settle the second condition.

**After the source's date:** all of the data is after 1997, so the whole record is out of sample for Gatev, Goetzmann and Rouwenhorst (2006). The `after the source` check fails: its Sharpe ratio is −0.14, and the mean excess over bills is −0.004% a period. So the edge did not carry over to this pair.

## The two legs did not always trade together

This matters more than the verdict's size. `HE` has 2,228 hourly bars and `LE` has 3,295. On 190 days `LE` has bars and `HE` has none, including 21 days in each of April and July 2026.

- **The cause is Yahoo's data.** Its hourly `HE=F` often follows another contract than its daily series does. The median hourly close was 9.9% above the daily close in April 2026, and 13.0% below it in July 2026. The harness drops such bars (#4350), and it is right to.
- **The effect on this rule:** each future counts its 120 bars on its own clock, so the two windows cover different days. On the bars that both share, the book held both legs 49% of the time and only one leg 18% of the time. In that 18%, it was a bet on one meat, not a pair.
- **A check with the legs aligned:** I also ran the rule outside the harness on the shared bars only, so that both legs open and close together. It made 19 round trips and earned +0.21% each before costs, with `t` +0.42. So the misaligned legs hide no edge that this sample can show. This check is not in the ledger, and no parameter was changed after it.
- **Smaller faults remain.** The harness keeps an hourly bar within 3% of the day's range. In several months the median hourly `LE` close was 2% to 5% from the daily close, so some switches between contracts of less than 3% are probably still in the prices.

While I wrote that check, a mistake in the script first read the daily bars from 2000 in place of the hourly ones. On those, the same rule with 120 daily bars lost 0.5 bp a day before costs, with `t` −0.64. It was not planned and it is not in the ledger. It also shows no sign of the claim.

## What it had to do without

- **Hourly bars of single contracts.** Without them, a third of the hog bars are missing, and the pair can't be held as a pair. The YAML lists the wanted dataset, Databento's CME bars.
- **A quoted spread.** The spread is estimated from hourly ranges, which is mostly volatility (#1175). The true cost is probably lower than 15.3%. But a gross return that can't be told from zero leaves little for a lower cost to save.
- **A sample with the power to see a small edge.** Nineteen aligned round trips can't show a return of 0.2% each.

## Literature

No literature issue was opened. The one paper that the thesis cites has its page in `docs/literature/`. This run was unattended and read no external source.
