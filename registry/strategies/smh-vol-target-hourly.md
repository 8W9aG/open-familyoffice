# Semiconductor stocks at a volatility target, measured hourly

Draw `draw-1218022444`: an explore draw for an hourly strategy in the equities market. This thesis was written before any test.

## The claim

The VanEck Semiconductor ETF (SMH), scaled each hour to a constant volatility measured on its last week of hourly bars, earns a higher Sharpe ratio than SMH bought and held. It also has a smaller drawdown, and the gain holds after Harvey et al.'s sample end.

## Why this test

`spy-vol-target-hourly` applies this rule to SPY and is a candidate (Sharpe +0.46 against SPY's +0.40, 2000 to 2026). `iwm-eem-vol-target-hourly` applies the same rule to US small companies and emerging markets. It gained over the whole span, but not after 2018. Harvey et al. (2018) find the gain for equities only in US large stocks and S&P 500 futures, and they warn against extending it to other assets. SMH holds US large companies, like SPY, but from one industry with about twice SPY's volatility and deep selloffs (2000 to 2002, 2008, 2022). So it tests whether the gain extends from the US market to a volatile US industry, with no change to the rule. The draw suggests SMH first. SMH has hourly bars back to 2000 (`alpha-vantage-intraday`), and no hourly strategy scales it by volatility yet. It is not a revision of `spy-vol-target-hourly`: it applies the same rule to another ticker, as `iwm-eem-vol-target-hourly` did, so it is a separate unit with no `family`.

## The mechanism

Equity volatility rises after losses (the leverage effect), but the expected return does not rise with it. So a position that falls as volatility rises holds less equity in the spells when the return per unit of risk is low. Harvey et al. say that this works like momentum. Semiconductor stocks are cyclical and their selloffs are long: SMH's predecessor fell by more than 80% from 2000 to 2002. If the leverage effect is general to US large companies, an industry with large swings in volatility shows it at least as strongly as the market. A week of hourly bars sees a selloff within a day or two, earlier than a daily window does.

The ones who lose are holders who keep the same exposure through turbulent spells and take the deeper losses.

## The sources

- **Main source:** Harvey, Hoyle, Korgaonkar, Rattray, Sargaison and Van Hemert (2018), "The impact of volatility targeting", *Journal of Portfolio Management*. Read in `docs/literature/impact-of-volatility-targeting.md`. Its data end in 2017 and it was published in 2018, so the span after 2017 is out of sample for it.
- **Moreira and Muir (2017)**, `docs/literature/volatility-managed-portfolios.md`, and the reply by Cederburg et al. in `docs/literature/volatility-managed-portfolios-reply.md`, which finds that the gain mostly fails in real time.
- **The repo's own results**, `spy-vol-target-hourly` and `iwm-eem-vol-target-hourly`, from which the window, target and buffer are taken unchanged.

## What the dependency graph says

SMH has no ticker report (`docs/tickers/SMH.md` does not exist), so section 4 could not be read. The draw suggests one edge into SMH from the build as of 2020-01-01: Denmark's three-month interbank rate (`fred/IR3TIB01DKM156N`) at a lag of four months, with a negative sign, on monthly data. The rule does not use it. It reads only SMH's own past hourly prices, and a monthly edge says nothing about hourly volatility.

## The exact rule

- Ticker: SMH, on Alpha Vantage's hourly bars (`alpha-vantage-intraday`).
- Each hour, measure SMH's volatility on its last 35 hourly bars (five sessions), as a figure a year.
- Hold SMH at the share that gives a 12% volatility a year, never above 1. Hold three-month Treasury bills with the rest.
- Keep a held position while its target is within 25% of it (`buffer: 0.25`), so the rule trades only when the volatility moves by more than that.
- Parameters: `window: 35`, `target: 0.12`, `buffer: 0.25`, all taken from `spy-vol-target-hourly`, none fitted here. SMH's volatility is near 30% a year, so the mean share will be near 40 to 50%.
- Benchmark: SMH bought and held.
- Costs: the harness's model. SMH has no quoted spread in the registry, so the harness uses its estimate from the hourly bars' range, and UK tax.

## The result expected, and what refutes it

Expected: a Sharpe ratio about 0.05 to 0.1 above SMH's, as for SPY and as Harvey et al. find for equities, with a drawdown well below SMH's. The return a year will be below SMH's, since the mean share is under one half.

Refuted if the net Sharpe ratio is at or below SMH's, or if the drawdown is not smaller. Also refuted if the gain is gone in the span after 2017 (the after-the-source check). A higher Sharpe ratio that the deflated Sharpe ratio, StepM or the exposure null does not support is weak evidence, not a confirmation: a fixed lower share in SMH could give the same drawdown.
