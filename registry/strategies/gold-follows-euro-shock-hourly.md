# Micro gold in the euro's direction for an hour after a euro futures shock

Draw `draw-1217221829`: an explore draw for an hourly strategy in the futures market. This thesis was written before any test.

## The claim

In the hour after an hourly bar in which Euro FX futures (`6E`) move by more than two standard deviations, COMEX micro gold futures (`MGC`) move in the euro's direction. A rise in the euro is a fall in the dollar, and gold is priced in dollars. So a position in `MGC` for one hour, long after a euro up-shock and short after a euro down-shock, earns more than bills after costs.

## The mechanism

Gold is priced in dollars, so a broad fall in the dollar raises gold's dollar price, and a broad rise lowers it. News about the dollar, such as US data, a Federal Reserve speech or a European Central Bank decision, comes first to the currency market. The euro against the dollar is the deepest currency pair in the world, and `6E` follows it on CME Globex. Gold takes in many other forces too: real rates, central-bank buying and the demand for a haven. A gold trader who watches gold and not the dollar may take an hour to see that a dollar move is broad and will last. This is the lead-lag that Lo and MacKinlay find in US stocks, where the returns of large, closely watched stocks lead those of small stocks. The ones who lose are the gold traders and liquidity providers who quote a gold price that does not yet hold the dollar's move.

The case against: both futures trade on CME Globex nearly 23 hours a day, and arbitrageurs and many algorithms watch both. A lead-lag between them may last seconds, not an hour. The sibling test `platinum-follows-gold-shock-hourly`, which took the same lead-lag from gold to platinum, was rejected after costs. A dollar shock can also come with a rise in real rates, which moves gold against the euro.

## The sources

- **Main source:** Andrew W. Lo and A. Craig MacKinlay, "When are contrarian profits due to stock market overreaction?", *Review of Financial Studies* 3(2), 1990 (`docs/literature/contrarian-profits-overreaction.md`). Its data are CRSP's weekly returns to 1987-12-31, its sample end. It was published in 1990. It finds that large stocks' returns lead small stocks' returns, and that about half of a weekly contrarian strategy's profit comes from such cross-effects.
- The paper is about weekly stock returns, not hourly futures. The transfer to the euro and gold, and to an hour, is this thesis's own. The whole backtest is after the source's sample end.
- Related units: `platinum-follows-gold-shock-hourly` (gold to platinum, hourly, rejected), `haven-fx-after-es-shock-hourly` (S&P 500 futures to the yen and the franc, hourly, rejected), and `gold-dollar-trend-long-dollar` (gold and the dollar index, weekly, candidate).
- No web search was made: this is an unattended run (#1528).

## What the dependency graph says

No ticker report exists for `MGC` or `6E` in `docs/tickers/`. The draw's suggested edges, from the build as of 2020-01-01, name `EURUSD=X` → `6E=F` (lag 1, sign +1, daily), and `DGS5` and `DGS3` → `MGC=F` (lag 3, sign −1, daily). None goes from `6E` to `MGC`, and the graph tests daily and monthly series, not hourly ones. So the thesis uses no edge of the graph, and sets no `edges`. The sign of the rates edges (higher Treasury yields, lower gold later) agrees in spirit with a slow response of gold to dollar news, but the rule does not read them.

## The exact rule

- **Traded:** `MGC`, Yahoo's continuous front-month micro gold future, hourly. **Read, not traded:** `6E`, hourly.
- **Euro shock:** the euro future's return over the last hourly bar, over the standard deviation of its last 120 one-bar returns (about five sessions of 23 bars). A value above 2 is an up-shock, below −2 a down-shock.
- **Entry:** after an up-shock, hold `MGC` long for the next bar. After a down-shock, hold `MGC` short for the next bar. Otherwise hold bills.
- **Parameters:** `one: 1`, `window: 120`, `high: 2`, `low: -2`. The window and threshold are those of `haven-fx-after-es-shock-hourly`. No other value is tried.
- **Benchmark:** cash (three-month bills, `DTB3`), because the book is out of the market in most hours and holds `MGC` long and short.
- **Costs:** the harness's per-contract futures costs and its range estimate of `MGC`'s spread.

## The result expected, and what refutes it

- **Expected:** a mean return in the hours held in the euro's direction above zero, and a Sharpe ratio above bills' after costs.
- **Refuted:** a net Sharpe ratio at or below 0 over bills, or a verdict that fails the deflated Sharpe ratio. A gross edge that the spread removes refutes it after costs too. With about two years of hourly bars, a small edge cannot be told apart from zero, so a weak positive result is not support.
