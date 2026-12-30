# Micro gold futures held against a large hourly move

Draw `draw-1227070318`: an explore draw (`strategies`, `futures`, `hourly`). It suggested `6E`, `MGC`, `HE`, `CT` and `PL`. This unit trades `MGC` (COMEX micro gold futures). I commit this thesis before any test.

## In brief

- **Claim:** Large one-hour moves in micro gold futures (`MGC`) reverse over the next four hours and beat bills.
- **Rule:** Hold `MGC` long for four hours after a drop beyond three hourly standard deviations, short after a rise, else bills.
- **Result:** Return −0.8% a year against bills' +4.2% from 2024 to 2026, Sharpe −0.64, with a drawdown of 12%; rejected.

## The claim

When COMEX micro gold futures (`MGC`) move more than three hourly standard deviations in one hour, the move reverses over the next four hours. Holding `MGC` against that move for four bars, and Treasury bills otherwise, earns more than bills after costs.

## The mechanism

Large one-hour moves in gold futures often follow stop cascades, margin calls, or brief liquidity gaps around scheduled releases and thin off-peak hours. Market makers who take the other side of urgent order flow widen quotes and push the price past fair value. Once that flow clears, liquidity returns and the price drifts back toward its prior level.

The contrarian trader earns the liquidity premium from urgent traders who demand immediate fills during the shock. The losers are traders who chase the move or exit on stops during the spike. The risk is real news, such as a surprise rate decision or geopolitical shock. When real news drives the move, the price keeps going and the contrarian loses.

## The sources

- Borgards, O., Czudaj, R. L. and Hoang, T. H. V. (2021). Price overreactions in the commodity futures market: An intraday analysis of the Covid-19 pandemic impact. *Resources Policy* 71, 101966. <https://doi.org/10.1016/j.resourpol.2020.101966>. The paper tests twenty commodity futures at frequencies from one minute to one hour, from 2019-11-20 to 2020-06-03. It reports that large intraday moves reverse in the next bars. Its sample end is `2020-06-03`, and its online publication date is `2021-01-15`, as recorded in `commodity-etf-hourly-shock-reversal.md`. Its literature review issue is `#2061`. Because the repo has not reviewed the full PDF, this thesis sets its own round threshold and hold length.

## Related units

- `commodity-etf-hourly-shock-reversal` (and its revisions `commodity-etf-intraday-shock-reversal`, `commodity-etf-shock-reversal-flat-night` and `commodity-etf-shock-reversal-midday`) tested Borgards, Czudaj and Hoang (2021) on hourly `GLD`, `SLV` and `USO`. Those ETFs trade only 6.5 hours a day on Alpha Vantage's grid, so they miss off-hours shocks and carry a 17.5-hour overnight gap.
- `fx-hourly-shock-reversal` carried the same paper to hourly spot currencies (`CHFUSD`, `JPYUSD`, `CADUSD`), using a three-sigma threshold and a four-bar hold, with range-estimated spreads.
- No unit in the registry tests this intraday overreaction rule directly on a 23-hour commodity future. `MGC` trades 23 hours a day on COMEX Globex and carries a quoted 1 bp spread since `2024-01-01`. Costs therefore do not rely on a range-based spread estimate.

## What the dependency graph says

`MGC` has no ticker research report in `docs/tickers/` yet. The latest dependency graph (`registry/graphs/all.json`, as of `2026-12-15`) includes `yahoo-finance/MGC=F` as a member, and `registry/graphs/suggested-edges.json` (`all-2020-01-01`) lists no suggested edge for `MGC`. This rule uses no dependency-graph edge. It reads only `MGC`'s own hourly returns.

## The exact rule

- **Ticker:** `MGC`, Yahoo Finance's hourly continuous front-month bars, back-adjusted by the harness at month-end before first notice.
- **Signal:** Each hour, divide `MGC`'s one-bar return by the standard deviation of its last `230` one-bar returns (about ten Globex sessions of 23 bars).
- **Shock definition:** A standardized return above `+3` is an up shock. A standardized return below `-3` is a down shock.
- **Position:** Hold `MGC` long for `4` bars after a down shock, and short for `4` bars after an up shock. Hold three-month Treasury bills (`DTB3`) otherwise. If both an up shock and a down shock fall inside the last `4` bars, net their counts and take the sign. Hold bills when the counts match.
- **Timing:** The harness fills one bar after the signal bar closes. A shock on bar `t` enters on bar `t+1` and stays open for four bars unless a new shock extends or reverses it.
- **Parameters:** `one: 1`, `window: 230`, `high: 3`, `low: -3`, `hold: 4`. I chose all parameters before any test, and I try no other values. This is trial 1 of a new family.
- **Benchmark:** Three-month Treasury bills (`cash`), because the rule is symmetric long and short and stays flat most hours.
- **Costs:** The harness's CME futures commission plus `MGC`'s quoted 1 bp spread (`registry/tickers/MGC.yaml`, since `2024-01-01`).
- **Source metadata:** `Borgards, Czudaj and Hoang (2021)`, `sample_end: 2020-06-03`, `published: 2021-01-15`. Yahoo's hourly bars start in 2024, so the whole test is out of sample.

## The result expected, and what refutes it

- **Expected:** The rule holds a position in fewer than 10% of hourly bars and keeps turnover modest. It earns a positive mean return before costs during held hours. With a 1 bp quoted spread, a modest gross reversal can survive costs and beat bills.
- **Refuted** if the net Sharpe ratio is not above `0`, or if the mean return of the held hours before costs is not above `0`.
- Yahoo keeps about 730 days of hourly bars (`#1360`), which gives low power for a rare-event strategy. Failing the deflated Sharpe ratio alone does not refute the mechanism if both gross held-hour return and net Sharpe are positive.

## The test

I ran `uv run python scripts/backtest.py mgc-hourly-shock-reversal` on Yahoo Finance's hourly `MGC=F` bars with `MGC`'s quoted 1 bp spread and CME commissions. The record spans `2024-07-29` to `2026-12-24` (`13,824` hourly bars, `30` months). One run ran, so the ledger counts `1` trial.

## The result

**Rejected.** From `backtests/mgc-hourly-shock-reversal.json`, net return is `−0.8%` a year (`−1.8%` total) against three-month Treasury bills' `+4.2%` a year (`+10.4%` total). Volatility is `7.4%`, Sharpe ratio is `−0.63`, Sortino ratio is `−0.86`, and maximum drawdown is `12.0%`. Returns are net of costs and before tax because the tax model excludes short positions.

Every statistical check failed:

- **Deflated Sharpe ratio:** `0.163` against `0.95` over `1` trial.
- **StepM:** fails to reject zero alpha at the `10%` family-wise error level.
- **Excess after costs and tax:** monthly Sharpe ratio over bills trails the benchmark by `−0.2498` (`p = 0.9172` over `30` months).
- **Pool candidate:** fails with `871` in-market periods, exposure-null `p = 0.899` against `0.05`, in-market return `−0.013%`, and in-market PSR `0.166` against `0.95`.
- **After the source:** all `13,824` periods fall after Borgards, Czudaj and Hoang's (2021) sample end (`2020-06-03`), with Sharpe `−0.07` against bills' `+23.69` and mean excess `−0.001%` per period.

**The thesis did not hold.** Exposure matched the pre-test expectation: the rule held `MGC` in `871` of `13,824` bars (`6.3%` time in market) across `235` spells. Both refutation conditions triggered. Net Sharpe (`−0.63`) sits below zero. Total trading costs were `5.36%` of capital (`2.28 bp` per spell, or `0.62 bp` per held hour), showing that `MGC`'s quoted 1 bp spread kept costs small. Yet the net in-market return over bills was `−1.27 bp` per held hour (standard error `1.32 bp`). That implies a gross in-market return of about `−0.65 bp` per held hour before costs.

The strategy trailed bills in every calendar year of the sample:

| Year | Bars | Held hours | Share held | Return minus bills |
| --- | --- | --- | --- | --- |
| 2024 | 2,465 | 157 | 6.4% | −0.43% |
| 2025 | 5,754 | 352 | 6.1% | −4.06% |
| 2026 | 5,605 | 362 | 6.5% | −6.55% |

Three-sigma hourly shocks in COMEX gold futures during 2024–2026 did not revert reliably over the next four hours. Lower trading costs could not save a rule whose gross return during held hours was already negative.

## What it had to do without

- **Long hourly history.** Yahoo Finance keeps about 730 days of hourly bars (`#1360`), which covers none of the repo's crisis windows (`2008`, `2020`). The YAML lists Databento's CME bars back to 2010 under `wanted`.
- **Exact contract rolls and intrabar entry.** Yahoo's continuous `MGC=F` series lacks explicit roll timestamps, so the harness adjusts at month-end before first notice. The rule also enters one bar after the shock bar closes, missing any bounce inside the first minutes after the spike.
- **Data quality flags.** The harness flagged `9` suspect moves and `395` revised bars in Yahoo's hourly `MGC=F` feed.

## Literature

I opened no new literature issue. Review issue `#2061` already tracks Borgards, Czudaj and Hoang (2021).
