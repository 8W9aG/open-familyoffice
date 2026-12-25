# Sell calls while policy uncertainty is high, buy VIX calls while it is low

Draw `draw-1225113612`: an explore draw for a daily strategy in the options market. This thesis is committed before any test.

## The claim

Always hold the S&P 500 with one option trade beside it. Let the news about economic policy choose the side of that trade. While US policy uncertainty is above its normal level of the last year, hold `CBOE-BXMD`, which sells a one-month 30-delta call each month. While it is below, hold `CBOE-VXTH`, which spends 0% to 1% of its value each month on one-month VIX calls. This earns a higher net Sharpe ratio than the two held in equal shares.

## The mechanism

- **When policy is uncertain,** investors can't diversify the risk of a new law, tariff or budget fight. Pástor and Veronesi's model says that they ask to be paid for it. If that pay is also in the price of options, the seller of a call collects it.
- **When policy news is quiet,** few investors want protection, so VIX calls should cost least. The book then owns them, before the next shock.
- **Who is on the other side.** In uncertain times, it is the investor who buys options because of the headlines. In quiet times, it is the seller of VIX calls who collects a small premium and forgets the jump.
- **Why both sides hold stocks.** The model puts a premium in stocks too when policy is uncertain. So the rule never leaves stocks, and only the option trade changes.

Against it:

- **The signal is late in a crash.** Policy news follows a crisis. If uncertainty rises while the fall is under way, the rule sells its VIX calls before they have paid in full.
- **A sold call loses in a rebound.** Uncertainty is highest near the bottom of a fall. `CBOE-BXMD` then caps the rise that follows.
- **The price may already be right.** High uncertainty can be followed by high volatility. Then the dear option is worth its price.
- **The stock exposure differs a little.** A sold call lowers the book's exposure to stocks, so a rise in stocks helps `CBOE-VXTH` by more than the option trade says.
- **The rule doesn't see the option's price.** It reads only words in newspapers. The VIX may hold all that they say.

## The sources

- **Pástor, L. and Veronesi, P. (2013).** Political Uncertainty and Risk Premia. *Journal of Financial Economics* 110(3), December 2013. Reviewed in `docs/literature/political-uncertainty-risk-premia.md`, from its abstract and a summary. It says that political uncertainty commands a risk premium, which is larger in a weak economy, and that it raises volatility. It tests stocks and not options. The review states no sample end, so I give none.
- **Kelly, B., Pástor, L. and Veronesi, P. (2016).** The Price of Political Uncertainty: Theory and Evidence from the Option Market. *Journal of Finance*. I name it from memory and have not read it for this draw. As I recall it, options whose lives span elections and summits are dearer. That is the nearest evidence to this rule. It studies dated events, and not a daily count of news.
- **Baker, S., Bloom, N. and Davis, S. (2016).** Measuring Economic Policy Uncertainty. *Quarterly Journal of Economics*. Also named from memory. It is the source of the index that the rule reads.

**Hindsight.** I know that policy uncertainty was high in autumn 2008, in August 2011, in the spring of 2020 and in the spring of 2025. I also know that `CBOE-VXTH` made most of its gain over `SPY` in 2008 and in March 2020, from the write-up of `put-write-with-vix-calls`. I have read the write-ups of `collar-when-vix-curve-inverted` and `option-overlay-momentum`. I have counted the rows of the uncertainty index, and I have computed no return on this rule and no value of its signal.

## What the dependency graph says

`CBOE-BXMD` and `CBOE-VXTH` have no report in `docs/tickers/`. The suggested edges of the build as of 2020-01-01 are empty. The uncertainty index was not in any build. The thesis uses no edge.

## The exact rule

- Tickers: `CBOE-BXMD` and `CBOE-VXTH`. Benchmark: the two bought and held in equal shares, the harness's default.
- Rebalance: daily, on daily bars.
- Signal: FRED's `USEPUINDXD`, the daily news-based Economic Policy Uncertainty index for the United States, which has a value on all seven days of the week.
- Condition: the mean of its last 30 values above the median of its last 365 values. When it is true, all in `CBOE-BXMD`. Otherwise, all in `CBOE-VXTH`.
- Parameters: `month: 30`, because each option lives for one month and because the daily value is noisy. `year: 365`, because the level of the index drifts over the years. `one: 1` only tells the two tickers apart in the grammar. This draw will try no other value.
- Timing: each value is read from the day after its ALFRED vintage. The first vintage is 2014-03-27. The harness gives each earlier value an estimated release, at the index's usual lag. Those earlier values are the ones that the authors had revised by 2014.
- Costs: the registry's roll cost and spread of each index.
- Sample: from about April 2006, when `CBOE-VXTH` starts.

## The result expected, and what refutes it

Expected: `CBOE-BXMD` on 40% to 55% of days, and about 10 switches a year. I expect a Sharpe ratio within 0.10 of that of equal shares, and no check on the excess over the benchmark to pass. The label may still be `candidate`, because both indices hold stocks and stocks rose.

Refuted if any of these is true:

- The net Sharpe ratio is at or below that of the two in equal shares.
- The net Sharpe ratio is at or below that of the better of `CBOE-BXMD` alone and `CBOE-VXTH` alone.
- On the days when the rule holds `CBOE-BXMD`, that index returned no more than `CBOE-VXTH` on average.
- On the days when the rule holds `CBOE-VXTH`, that index returned no more than `CBOE-BXMD` on average.
