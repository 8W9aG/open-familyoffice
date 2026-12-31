# Put-writing, with gold or the dollar on trend and the dollar on the two-year yield, under hierarchical risk parity

Draw `draw-1231120750`: an explore draw for a weekly portfolio in the options market. This thesis is committed before any test.

The draw suggested two strategies and `hrp` weighting. I use the weighting. I leave out both strategies, because each is rejected and adds no source of return:

- `iron-condor-when-options-dear` has lost to bills since 2010. It sells the same S&P 500 options as the put rule below.
- `fx-havens-fed-holdings-growth` returned 1.2% a year, below bills, and its timing was no better than a random one.

In their place I use three weekly rules that no portfolio holds yet.

## In brief

- **Claim:** Two rules that can go long or short the dollar lift a put-writing rule's Sharpe ratio and cut its drawdown by a third.
- **Rule:** Each week, hold the three rules at hierarchical risk parity weights from their last 252 daily returns, with no capital for a rule in bills.
- **Result:** Sharpe +0.43 against buy and hold's +0.16 from 1996 to 2026, with a drawdown of 21% against 24%; candidate.

## The claim

Two rules that can go long or short the dollar give a put-writing rule other sources of return. At hierarchical risk parity weights, the three have a higher net Sharpe ratio over bills than the put-writing rule alone, and less than two thirds of its maximum drawdown.

## The mechanism

- **The put rule is paid for bearing stock crashes.** `put-write-carry-pair-volatility` sells a one-month put on the S&P 500 each month, and sells less while the Australian dollar is turbulent in yen. The buyers of puts pay for insurance. The rule loses when stocks fall fast.
- **The gold rule follows two trends.** `gold-dollar-trend-dollar-basket` holds `GLD`, unless the dollar index is above its 126-day mean and gold is at or below its own. Then it is long the dollar against five currencies.
- **The yield rule follows the Federal Reserve.** `fx-dollar-two-year-yield-trend` is long the dollar after the two-year Treasury yield has risen for a year, and short the dollar after it has fallen.
- **Why these and not Treasuries.** `options-weekly-overlay-claims-gold-hrp` held Treasuries beside its option rule, and its largest drawdown was in 2022, when stocks and Treasuries fell together. A rise in rates that hurts both should help a position that is long the dollar.
- **Who loses.** Nobody new. The members' write-ups say who pays each premium. The portfolio claims only that the three risks offset each other.

**Why hierarchical risk parity.** The gold rule and the yield rule can both be long the dollar at the same time. HRP reads the correlation and can put the two in one cluster, so that one bet doesn't get two shares.

**Why a buffer.** `options-weekly-put-write-commodities-bond-trend-hrp` had weights that moved each week, and its costs were high. A position here stays when its target is within a quarter of its size.

**The weak points:**

- In a rush for cash the dollar rises while US yields fall. Then the yield rule is short the dollar and loses together with the put rule, as in the autumn of 2008.
- HRP weights by variance and doesn't read returns. The yield rule has the lowest volatility of the three, so it can get the most capital while it earns the least.
- A member in bills has weight 0, and the others take its capital.

## The sources

- López de Prado (2016), reviewed in `docs/literature/hierarchical-risk-parity.md`: HRP has a lower variance out of sample than minimum variance or inverse variance. The evidence is a simulation of 10 assets.
- DeMiguel, Garlappi and Uppal (2009), reviewed in `docs/literature/optimal-versus-naive-diversification.md`: 1/N is hard to beat out of sample. So the write-up compares HRP with 1/N.
- Moskowitz, Ooi and Pedersen (2012), reviewed in `docs/literature/time-series-momentum.md`: trend rules had their best returns in extreme markets. That is when a seller of puts loses.
- Menkhoff, Sarno, Schmeling and Schrimpf (2012), reviewed in `docs/literature/carry-fx-volatility.md`: the source of the put rule's scale.

These are sources of the method or of one member. None tests this combination, so there is no source date to split the backtest at.

**Hindsight.** This is not a blind test. I read the results of all three members before I chose them. The put rule has a Sharpe ratio of +0.73 before bills are taken off, and a drawdown of 22%. The gold rule has +0.55 and 47%. The yield rule has +0.19 over bills and 22%, and it is rejected. I know that the yield rule gained 9.3% in 2022 and lost 6.3% in 2008. So the spec sets `chosen_by_results`. I have not computed any return or correlation of the mix.

## What the dependency graph says

The reports on `GLD` and `CADUSD` in `docs/tickers/` say that the latest build has no usable edge into either. `CBOE-PUT` has no report. The suggested edges of the build as of 2020-01-01 are an empty list. The portfolio uses no edge.

## The exact rule

- **Members:** `put-write-carry-pair-volatility`, `gold-dollar-trend-dollar-basket` and `fx-dollar-two-year-yield-trend`, all weekly, each with the parameters of its registered spec.
- **Weighting:** `hrp`, with `window: 252`, the window that the other option portfolios use. No other window is run.
- **Buffer:** 0.25, the value that the other buffered option portfolios use. No other value is run.
- **Costs and defaults:** the harness's defaults for venue, tax and bills. Orders are netted across members before costs.

## The result expected, and what refutes it

The members start in different years: the yield rule in 1996, the gold rule in 2005 and the put rule in 2008. So I judge the claim on the **shared span**: from the first day that the put rule is in the market, on the members' returns in the same run. All Sharpe ratios are over bills.

I expect these five things on the shared span:

1. The portfolio's Sharpe ratio is 0.00 to 0.20 above the put rule's.
2. Its maximum drawdown is below two thirds of the put rule's.
3. Its return a year is below the put rule's.
4. Its return from 2022-01-03 to 2022-10-12 is above the put rule's.
5. Its Sharpe ratio is within 0.10 of that of the three members at a third each.

The claim is refuted if the Sharpe ratio is not above the put rule's, or if the maximum drawdown is not below two thirds of the put rule's. The rule will not change after the test, whatever the result.

## The result

The test: `scripts/backtest_portfolios.py --only options-weekly-put-write-dollar-yield-trend-hrp`, once, so the ledger counts 1 trial. The data runs from 1996-11-01 to 2026-12-30 (8,681 daily periods). The benchmark is the tickers bought and held. The record is `backtests/portfolios/options-weekly-put-write-dollar-yield-trend-hrp.json`.

**Verdict label: candidate.** The deflated Sharpe ratio is 0.991 against the level 0.95, over 1 trial. The excess check passes: the monthly Sharpe ratio over bills beats the benchmark's by 0.086 (one-sided p 0.07, against the level 10%). One check keeps the portfolio from "paper trade". The members were chosen with their results known, and no period ends after the choice on 2026-12-31.

**Did the thesis hold? No. It is refuted, by a very small margin on the drawdown.** The claim had two parts, and it needed both. They are judged on the shared span, from 2008-02-05, the first day that the put rule is in the market (5,758 periods).

| Claim, on the shared span | Needed | Result |
| --- | --- | --- |
| Sharpe ratio over bills against the put rule's | above +0.64 | Yes, +0.82 |
| Maximum drawdown | below 14.38%, two thirds of 21.57% | **No**, 14.49% |

All rows are net of costs and come from the same record. They are before UK tax. The harness has no tax rules for short positions, so the verdict's excess is before tax too.

| From 2008-02-05 | Total | A year | Volatility | Sharpe over bills | Max drawdown |
| --- | ---: | ---: | ---: | ---: | ---: |
| **The portfolio** | **+224%** | **+6.4%** | **6.1%** | **+0.82** | **−14.5%** |
| The put rule alone | +313% | +7.8% | 10.4% | +0.64 | −21.6% |
| The gold rule alone | +242% | +6.7% | 15.4% | +0.40 | −46.6% |
| The yield rule alone | +117% | +4.2% | 7.0% | +0.41 | −20.9% |
| The members at a third each | +238% | +6.7% | 6.9% | +0.75 | −14.3% |
| The benchmark | +43% | +1.9% | 8.7% | +0.09 | −24.5% |
| Bills (`DTB3`) | +32% | +1.5% | | | 0.0% |

The row of a third each resets each day and pays no extra cost for that. It explains the result, and no choice was made from it.

The five expectations:

| Expected | Result |
| --- | --- |
| Sharpe ratio 0.00 to 0.20 above the put rule's | Yes, 0.18 above |
| Drawdown below two thirds of the put rule's | **No**, 14.49% against 14.38% |
| Return a year below the put rule's | Yes, +6.4% against +7.8% |
| Return from 2022-01-03 to 2022-10-12 above the put rule's | Yes, +7.7% against −9.6% |
| Sharpe ratio within 0.10 of a third each | Yes, 0.06 above |

**The gain in the Sharpe ratio is not certain.** Each gap has a 95% interval from a circular block bootstrap, with 4,000 draws in blocks of 63 periods:

| The portfolio's Sharpe ratio less that of | Gap | 95% interval |
| --- | ---: | --- |
| The put rule alone | +0.18 | −0.22 to +0.54 |
| The members at a third each | +0.06 | −0.19 to +0.32 |
| The benchmark | +0.72 | +0.25 to +1.22 |

**HRP did not beat 1/N.** The harness's own 1/N run keeps an idle member's share in bills. Over the full record its Sharpe ratio over bills is +0.60 against +0.43 here, with a drawdown of 14.6% against 20.8%. Before 2005 only the yield rule trades. HRP then gives it all of the capital, and 1/N gives it a third. So that gap comes at least in part from years with one member. On the shared span the two weightings can't be told apart.

**Where the drawdown came from: the case that the thesis named.** It ran from 2008-03-18 to 2009-03-09. The yield rule lost 20.6%, the put rule 16.6% and the gold rule 6.0%. The two-year yield had fallen, so the yield rule was short the dollar while the dollar rose. From 2008-09-02 to 2008-11-20 it lost 13.5%, more than the 12.0% of the put rule.

**In four later falls, the mix helped each time:**

| Span | The portfolio | Put rule | Gold rule | Yield rule |
| --- | ---: | ---: | ---: | ---: |
| 2018-10-01 to 2018-12-24 | −0.5% | −14.8% | +4.9% | +2.0% |
| 2020-02-20 to 2020-03-23 | −6.3% | −21.6% | −3.0% | −5.9% |
| 2022-01-03 to 2022-10-12 | +7.7% | −9.6% | +5.9% | +17.5% |
| 2025-02-19 to 2025-04-08 | −5.3% | −11.8% | +1.7% | +1.2% |

In 2020 the yield rule lost too, for the same reason as in 2008. The portfolio lost less than the put rule there because it held less of it, not because the other two gained. I chose the spans of 2018, 2020 and 2025 from the put rule's own write-up.

**By span,** the Sharpe ratio over bills:

| | 2008 to 2009 | 2010 to 2015 | 2016 to 2019 | From 2020 |
| --- | ---: | ---: | ---: | ---: |
| **The portfolio** | **+0.66** | **+0.77** | **+0.65** | **+1.05** |
| The put rule alone | +0.86 | +0.81 | +0.42 | +0.56 |
| The gold rule alone | +0.60 | −0.05 | +0.46 | +0.68 |
| The yield rule alone | +0.04 | +0.83 | −0.12 | +0.53 |
| A third each | +0.83 | +0.60 | +0.59 | +0.95 |

The portfolio was below the put rule until 2015 and above it after. So the whole gain is recent.

**The correlations are low, and that is the source of the gain.** On the shared span the daily correlation of the put rule with the gold rule is 0.00, and with the yield rule 0.12. The gold rule and the yield rule correlate at 0.11, so the shared dollar position that HRP was chosen for hardly shows. Over the full record the mean weights are 28% in the put rule, 20% in the gold rule and 51% in the yield rule. As the thesis feared, the member with the lowest volatility got the most capital, and it is the one that was rejected.

**False bars do not explain the miss.** #3156 lists false bars in the yen and the franc in 2008 and 2009, inside the drawdown. After I saw the result, I ran the portfolio again on a copy of the store without them. The store held six: five of the yen in 2008, and the franc's of 2009-02-06. On the shared span the drawdown is then 14.52% in place of 14.49%, still above the 14.38% that the claim needed. The Sharpe ratio stays at +0.82, and the label stays candidate. This run changes no record and no verdict.

**What could come next.** One change comes from this result, and it would be a new trial in this line. It was not run: fixed equal weights, with an idle member's share in bills. The harness's 1/N run of these members already shows its result, so that revision would not be a blind test.

## What it had to do without

- **Options data before 2007.** `CBOE-PUT` starts in January 2007 here, so the shared span has one long bear market, and the drawdown test rests on it. `put-write-carry-pair-volatility` lists older option chains under `wanted`.
- **Clean yen and franc bars in 2008 and 2009 (#3156).** The diagnostic above gives their effect.
- **Tax on short positions.** The harness has no rule for it.
- **A regulated venue for the currency pairs.** Yahoo's quotes come from interbank venues.

The portfolio adds no `wanted` entry of its own. This was an unattended run, so no new source was read. Each source has its review in `docs/literature/`, so this draw opens no literature issue.
