# Fade a large weekend gap in micro gold futures

## In brief

- **Claim:** Micro gold futures that open after the weekend more than 0.4% from their Friday close move back toward it over the next day.
- **Rule:** For the first 24 hourly bars after a weekend gap of more than 0.4%, hold MGC against the gap, else bills.
- **Result:** Return −5.4% a year against bills' +4.2% from 2024 to 2026, Sharpe −1.60, with a drawdown of 19%; rejected.

## The claim

When COMEX micro gold futures (`MGC`) open after the weekend more than 0.4% away from their Friday close, they move back toward the Friday close over the next day. A rule that holds `MGC` against such a gap for the first 24 hourly bars of the week, and bills at other times, earns more than bills after costs over Yahoo's hourly sample.

## The mechanism

CME Globex shuts gold from Friday 17:00 to Sunday 18:00 New York time, but news still comes in, and gold is the asset that people buy on news of war or crisis. At the Sunday open, Asia's day has not begun, few traders quote, and the book is thin. Orders that built up over the weekend, such as stop orders and hedges after the news, meet that thin book, so the first price can overshoot the news. When Tokyo, Shanghai and then London trade, the market has depth again, and liquidity providers take the other side of the overshoot. The rule takes the side of these liquidity providers. Those who lose to it are the traders who must trade at the open and pay for immediacy in a thin market.

This is the mechanism of Dao, McGroarty and Urquhart (2016) for spot FX, put on a second market. The registry's FX unit on it, `fx-weekend-gap-reversal`, was rejected: the large gaps reversed by about a fifth in the first day, and the two fills of each trade cost about as much. Gold differs in two ways that could help. Its weekend news is larger, because it is a haven, and `MGC` has a quoted spread of 1 bp (`registry/tickers/MGC.yaml`), so each trade costs less, as a part of the gap, than in the pairs with 2 or 3 bp. The rule is the same rule on a new market, so it is a trial in the family of `fx-weekend-gap-reversal`, and the family's deflated Sharpe ratio counts both.

This is an `explore` draw on hourly `futures`. The draw suggests `MGC`. No unit trades a weekend gap in a future. The earlier hourly gold units trade times of day (`precious-metals-overnight-*`) and FOMC days (`metals-pre-fomc-gold`, `metals-post-fomc-drift`, `gold-fomc-statement`).

## The sources

- Dao, T. M., McGroarty, F. and Urquhart, A. (2016). A calendar effect: Weekend overreaction (and subsequent reversal) in spot FX rates. *Journal of Multinational Financial Management* 37–38, 158–167. <https://doi.org/10.1016/j.mulfin.2016.11.001>. The paper is about spot FX, not gold. Its abstract states the publication year, 2016, but not its sample end, so the spec gives `published: 2016` and no sample end. Issue #2482 asks for its review. No page in `docs/literature/` covers it, and this unattended run reads no external page.

## The dependency graph

The draw suggests daily edges into `MGC=F` from FRED's `DGS5` and `DGS3`, at a lag of 3 days with a negative sign. No ticker report in `docs/tickers/` covers `MGC` or `GC`. The rule reads only `MGC`'s own hourly bars across the weekend, so it uses no edge of the graph, and it neither agrees nor disagrees with one.

## The exact rule

- Ticker: `MGC`, from Yahoo Finance's continuous front-month series `MGC=F`. Its hourly bars stop on Friday afternoon New York time and start again on Sunday evening.
- Horizon: hourly.
- The gap: `gap(hours, hold)` with `hours: 24`, so the break is the weekend or a holiday. Its value is the log change from the last close before the break to the close of the first bar after it, for the first `hold` bars after the break.
- Gate: `gap(hours, hold) > $big or gap(hours, hold) < $small`, with `big: 0.004` and `small: -0.004`. Gold's daily volatility is about twice that of a major currency pair, so the FX unit's 0.2% is doubled. The level was chosen before the test and isn't tuned.
- Score: `difference($zero, gap(hours, hold))`, with `zero: 0`. With `side: sign`, a gap up is held short and a gap down is held long.
- Hold: `hold: 24` bars, as in the FX unit: about the Asian, London and New York sessions of Monday.
- Sizing: all of the book in `MGC` while the gate holds, else bills.
- Benchmark: cash (three-month bills), because the rule is long and short in turn, and out of the market most of the week.
- Costs: `MGC`'s quoted spread of 1 bp and the futures fee per contract.

A roll of Yahoo's continuous series on a weekend would show as a false gap. Yahoo doesn't state the day of the roll (#464), so the test can't remove it.

## The result expected, and what refutes it

Expected: a positive return before costs, of a part of the gap. Each trade makes two fills, at about 1 bp of spread each, against a gap of at least 40 bp, so if a fifth of the gap reverses, the net return is positive. Yahoo keeps about two years of hourly bars, so the sample has about 100 weekends, and gold gaps by more than 0.4% on only some of them. So the verdict is likely `inconclusive` or `rejected` on the deflated Sharpe ratio, whatever the sign.

Refuted: a return before costs that is not positive, which says that large weekend gaps in gold didn't reverse in the first day over this sample. A positive return before costs that the costs remove refutes the rule as a trade, not the pattern.

## The result

The test: `scripts/backtest.py gold-futures-weekend-gap-reversal`, on Yahoo's hourly bars of `MGC` from 2024-07-22 to 2026-12-11 (13,765 periods). Idle cash earned the three-month bill rate, and costs came from `MGC`'s quoted spread of 1 bp and the fee per contract.

**Verdict label: rejected.** The deflated Sharpe ratio is 0.018 against the level 0.95, over the family's 2 trials. StepM doesn't reject a zero alpha, and the mean excess over bills is −0.0013% a period.

| Metric | Strategy, net |
| --- | --- |
| Total | −8.7% |
| A year | −3.7% |
| Volatility | 6.8% |
| Sharpe ratio | −1.20 |
| Max drawdown | −16.7% |

Bills earned about 4.2% a year over the same span. The book was in the market 8.8% of the hours, 1,205 hourly periods in all. Costs came to 1.1% of capital, so most of the loss came before costs. The harness's trading-speed check agrees: the return before costs isn't positive.

**The large gaps carried on, and didn't reverse.** A count from the same cached bars, after the test, shows this. The bars have 137 breaks of 24 hours or more: the weekends and some holidays. In 55 of them the gap was more than 0.4%, with a mean size of 110 bp, 30 up and 25 down. From the close of the second bar after the break, where the rule fills, to the close of the 24th, gold moved further in the gap's direction by a mean of 41 bp (standard error 21 bp). The rule's side was right in only 45% of them. Over all 137 breaks, the mean move against the gap was −7 bp (standard error 12 bp). So the result is the opposite of the thesis, at about two standard errors, and over a sample in which gold rose fast and swung widely, as on 30 January to 2 February 2026.

The thesis is refuted: the return before costs is not positive. The weekend overreaction that the FX unit found in a weak form doesn't appear in gold. A haven that gaps on weekend news seems to keep moving with the news on Monday, when the rest of the market reacts too.

**After the source.** The source states no sample end, so the split is at its publication, 2016-12-31, and all 13,765 periods are after it. The harness's out-of-sample report gives a Sharpe ratio of −0.56 after the date, and the mean excess over bills is below 0.

## What it had to do without

- **A long sample.** Yahoo keeps hourly bars of `MGC` only from July 2024, so the test has about 125 weekends and 55 large gaps. The YAML's `wanted` names Databento's CME data, which would give hourly bars of each gold contract from 2010.
- **The roll dates.** Yahoo's continuous series doesn't state the day of each roll (#464), so a roll on a weekend can show as a false gap. The harness's futures-roll check warns about it.
- **The source's own rule, and a source on gold.** The paper is on spot FX, and only its abstract has been read, so the threshold (0.4%), the hold (24 bars) and the market are this unit's choices.
- **The first price after the weekend.** The gap is measured to the close of the first hourly bar after the break, and the rule can trade only at the close of the next bar.

## Literature

- Issue #2482 already asks for the review of Dao, McGroarty and Urquhart (2016). This unit cites no other source, so it opens no new literature issue.
