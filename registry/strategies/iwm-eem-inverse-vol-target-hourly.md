# Small-cap and emerging-market stocks at equal risk and a volatility target, measured hourly

## The claim

A book of IWM (US small companies) and EEM (emerging-market stocks) earns a higher Sharpe ratio than the same two ETFs bought and held in equal shares, and a smaller drawdown, when each hour it does two things. It weights each ETF by the inverse of its own volatility. Then it scales the book to a constant volatility. The volatility for both steps is measured on the last week of hourly bars. The claim must also hold after 2018, the span after the main source.

## Why this revision

This is a revision of `iwm-eem-vol-target-hourly`, a new trial in its family (`family: iwm-eem-vol-target-hourly`). That unit held IWM and EEM in equal shares and scaled only the whole book. It was a candidate: Sharpe +0.35 against 1/N's +0.30 from 2000 to 2026, with a drawdown of 30% against 60%. But it failed as its thesis was stated:

- After 2018, its Sharpe ratio was +0.33 against the benchmark's +0.38. The gain was only in the years before the source.
- The exposure null found no skill in the timing (p = 0.992). A fixed lower share did as well.
- Its write-up named one gap: "One book, not two. The harness scales the whole book to its target, so IWM and EEM are not scaled one by one. Harvey et al. scale each asset."

This revision addresses that gap, as far as the grammar lets it. With `weights: inverse_volatility`, the interpreter sizes each ETF by 1/σ of its own last 35 hourly changes. Then `target_volatility` scales the book. For two assets, this is close to the two-step scaling that Harvey et al. test on the 60/40 book: each asset to its own target, then the whole book. It is not the same. The sum of the 1/σ weights is fixed at the gross before the book step, so the scale of each asset comes from the book step only. Only one thing changes from the parent: `weights: equal` becomes `weights: inverse_volatility`. The window, target and buffer stay the same.

## The mechanism

Equity volatility rises after losses (the leverage effect), but the expected return does not rise with it. So a position that falls as volatility rises holds less equity when the return per unit of risk is low. The parent's book was equal in shares, so its risk was mostly that of the more volatile ETF at each time. When one market alone has a turbulent week, such as EEM in an emerging-market currency crisis or IWM in a US regional bank selloff, the book step cuts both ETFs. The inverse-volatility step cuts mainly the turbulent one, and keeps the calm one. So the timing acts on each market's own volatility, which is where the leverage effect occurs. That is the part of the timing that the exposure null could see as skill.

Harvey et al. (2018) report, for the 60/40 test, that scaling each asset raised the Sharpe ratio from 0.80 to 0.87, and scaling the portfolio too raised it to 0.90 (`docs/literature/impact-of-volatility-targeting.md`). The portfolio step "essentially adjusts for time variation in the correlation between different assets". The parent did only the portfolio step.

The ones who lose are holders who keep the same exposure to a market through its turbulent spells, and take the deeper losses at too little return for the risk.

## The sources

- **Main source:** Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The impact of volatility targeting", *Journal of Portfolio Management*. Read in `docs/literature/impact-of-volatility-targeting.md`. Its data end in 2017 and it was published in 2018, so the span after 2018 is out of sample for it.
- **Moreira and Muir (2017)**, `docs/literature/volatility-managed-portfolios.md`, and the reply in `docs/literature/volatility-managed-portfolios-reply.md`, for the same mechanism scaled by variance.
- **The parent unit**, `iwm-eem-vol-target-hourly`, and its write-up, which named the gap that this revision addresses.

## What the dependency graph says

`docs/tickers/IWM.md` (section 4, `data_through` 2026-12-09) says that the latest build has no usable edge for IWM. EEM still has no ticker report. The rule uses no edge. It reads only each ETF's own past hourly prices. IWM's absolute daily returns are autocorrelated at 0.255, 0.265 and 0.184 at lags 1, 5 and 21, so its volatility clusters. The rule needs that condition, and now needs it for each ETF alone.

## The exact rule

- Tickers: IWM and EEM, on Alpha Vantage's hourly bars (`alpha-vantage-intraday`).
- Each hour, weight each ETF by 1/σ of its last 35 one-bar changes (`weights: inverse_volatility`), long only.
- Measure the book's volatility on its last 35 hourly bars (five sessions), as a figure a year. Scale the book down to 12% a year, never above a gross exposure of 1. Hold three-month Treasury bills with the rest.
- Keep a held position while its target is within 25% of it (`buffer: 0.25`).
- Parameters: `window: 35`, `target: 0.12`, `buffer: 0.25`, all from the parent, none fitted here.
- Benchmark: 1/N of IWM and EEM bought and held.
- Costs: the harness's model, with each ETF's quoted spread and UK tax.
- Trials: this is the second trial in the family, so the deflated Sharpe ratio counts two.

## The result expected, and what refutes it

Expected: a Sharpe ratio a little above the parent's +0.35, so about 0.05 to 0.1 above 1/N's, with a drawdown well below 1/N's. The test that matters is after 2018: the revision should keep a Sharpe ratio at or above the benchmark's there, which the parent did not.

Refuted if the net Sharpe ratio is at or below 1/N's over the whole span, or if the drawdown is not smaller. Also refuted if the Sharpe ratio after 2018 is at or below the benchmark's (the after-the-source check), or if the exposure null again finds no skill in the timing (p above 0.05). A higher Sharpe ratio that the deflated Sharpe ratio or StepM does not support is weak evidence, not a confirmation.
