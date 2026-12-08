# Asymmetric Volatility in Cryptocurrencies

**Citation.** Dirk G. Baur (University of Western Australia) and Thomas Dimpfl (University of Tübingen). "Asymmetric volatility in cryptocurrencies". *Economics Letters* 173, December 2018, pp. 148–151. [doi.org/10.1016/j.econlet.2018.10.008](https://doi.org/10.1016/j.econlet.2018.10.008). The journal received it on 3 September 2018 and accepted it on 4 October 2018. The prices come from coinmarketcap.com. The manuscript links no code or data, and states no funding. Crossref lists no correction or retraction.

**Status.** **Used.** The thesis of the registered strategy `crypto-vol-managed-trend` cites the paper as its reason to doubt a leverage effect in crypto. No code depends on it. The full text supports a weaker claim for Bitcoin and Ether than the abstract does.

**Read.** Read on 2026-12-08 from the accepted manuscript, 15 pages, which the maintainer supplied. A model (Claude) read all of it in the authors' own words, with Tables 1 to 3. The paper has no figures. I did not see the copy-edited article, so its wording or numbers may differ. The counts marked "my count" below come from the printed tables.

## Summary

**Claim.** In most of the 20 largest cryptocurrencies, "positive shocks increase the volatility by more than negative shocks", the opposite of equities. Bitcoin and Ether are the exceptions, with "only weak evidence". The authors explain the pattern with uninformed traders who buy into rises, and informed traders who act against falls.

**Method.**

- **Data:** daily US dollar prices of the 20 largest coins by market capitalisation. Bitcoin and Litecoin start on 28 April 2013, and each other coin at its introduction. All series end on 8 August 2018. The series have from 310 to 1,928 log returns.
- **Measure 1, a threshold GARCH model** (Glosten, Jagannathan and Runkle 1993). The mean is an AR(1), and the errors are normal. The variance is $h_t = \omega + \alpha\varepsilon_{t-1}^2 + \gamma\varepsilon_{t-1}^2 I(\varepsilon_{t-1}<0) + \beta h_{t-1}$. A gain enters with $\alpha$ and a loss with $\alpha + \gamma$. So a negative $\gamma$ means that gains raise volatility by more. Equities usually have a positive $\gamma$. The standard errors allow for a misspecified error distribution, by a method that the paper doesn't name.
- **Measure 2, a quantile autoregression** (Baur and Dimpfl, then forthcoming). It regresses each quantile of the return on the day before's return. The indicator $\delta$ is the mean slope over the quantiles 0.01 to 0.10, less the mean slope over 0.90 to 0.99. A negative $\delta$ means the same as a negative $\gamma$.
- **Baselines:** none is estimated. The equity pattern comes from earlier work.

**Findings, as the source reports them.**

| Coin | Returns | $\alpha$ | $\gamma$ | p-value of $\gamma$ | $\delta$ |
| --- | --- | --- | --- | --- | --- |
| Bitcoin | 1,928 | 0.1273 | −0.0043 | 0.9017 | +0.1335 |
| Ether | 1,097 | 0.2509 | −0.0278 | 0.6430 | +0.0479 |
| XRP | 1,830 | 0.5963 | −0.2742 | 0.1410 | −0.3075 |
| Litecoin | 1,928 | 0.1261 | −0.0708 | 0.0611 | −0.1485 |
| Stellar | 1,464 | 0.2281 | −0.1238 | 0.1065 | −0.5260 |
| Monero | 1,539 | 0.1545 | −0.1066 | 0.0077 | −0.0758 |
| Dash | 1,636 | 0.2371 | −0.0341 | 0.6068 | −0.0658 |
| BNB | 379 | 0.0479 | −0.1569 | 0.0000 | −0.3944 |

These are the two largest coins, the other five with more than 1,400 returns, and BNB. Over all 20 coins:

- $\gamma$ is negative for 18. The authors name the exceptions, XEM and OMG.
- $\gamma$ is significant at 5% for 2 coins, Monero and BNB, and at 10% for Litecoin too (my count).
- $\delta$ is negative for 17. The exceptions are Bitcoin, Ether and Zcash (my count).

The authors state the exceptions: the effect holds for most coins, "with the most prominent exceptions being the two largest, Bitcoin and Ethereum."

## Where the claims go beyond the evidence

**The abstract drops the exceptions.** It reports the asymmetry "for the 20 largest cryptocurrencies". The text and the conclusion exempt Bitcoin and Ether, the two largest. A reader of the abstract alone gets the wrong result for both.

**Few of the estimates are significant.** The text counts signs, and 18 of 20 have a negative $\gamma$. Only 2 of the 20 are significant at 5%, and the paper doesn't say so. The coins move together, so the 18 signs are not 18 independent observations. The paper gives no joint test and no correction for 20 tests.

**The second measure has no error.** Table 3 gives $\delta$ with no standard error, interval or test. It rests on the most extreme tenth of each tail. For a coin with 310 returns, that is about 31 days a side.

**One of the two significant results is doubtful.** BNB's $\beta$ is 1.0000, at the edge of what the model allows, and every p-value in its row prints as 0.0000. Its $\alpha + \gamma$ is −0.109, so a loss would lower the next day's variance. Such a fit is a sign of a failed optimisation. The paper doesn't discuss it.

**Normal errors on very fat tails.** The kurtosis in Table 1 is 10.8 for Bitcoin, 68.1 for Ether and 615.4 for Tether. A few days can set a GARCH estimate on such data. Ether's smallest log return is −1.302, a fall of 73% in a day, and the paper tests no sample without it. The quantile measure is the authors' answer to outliers. For Bitcoin and Ether it has the opposite sign to $\gamma$.

**One period, and coins chosen at its end.** The 20 coins were the largest when the authors downloaded the data, so they are survivors that had risen. Eight of them have fewer than 425 returns, so their samples are mostly the boom of 2017 and the fall of 2018. The authors cite Bouri et al. (2017), who find that Bitcoin's asymmetry changed over the years. They test no subperiods themselves.

**The traders are not observed.** The paper has no data on who trades. "Fear of missing out", pump and dump schemes and informed contrarians are readings of the coefficients. The authors say that the findings are "consistent with" them. One of the 20 coins is Tether, a stablecoin, for which these stories make little sense.

## Use in this repo

**What it means for Bitcoin and Ether: no asymmetry that can be measured.** In the GARCH model, a loss enters Bitcoin's variance with 0.1230 and a gain with 0.1273. For Ether the two are 0.2231 and 0.2509. Neither difference is significant. The quantile measure points weakly towards the equity pattern. So the paper gives no ground to say that these two coins have the inverse of the leverage effect.

**The repo's own estimate agrees.** [The paper on `crypto-vol-managed-trend`](../../papers/crypto-vol-managed-trend/README.md) regresses the next 30 days' log volatility on daily gains and losses (Table 5). The gain's effect less the loss's is −0.002 for Bitcoin (t = −0.13) and −0.004 for Ether (t = −0.31). Its data run to December 2026, with another estimator. Two methods and two spans thus find no clear asymmetry in either coin.

**What it means for scaling by total volatility.** Harvey et al. (`impact-of-volatility-targeting.md`) explain the gain in equities by the leverage effect. Volatility rises after losses, so the scaled position falls after losses, which works like momentum. Three cases follow:

- **Bitcoin and Ether:** the scale cuts the position about equally after a large gain and a large loss. It controls risk, and it adds neither momentum nor its opposite. Don't expect the Sharpe ratio gain of equities from this channel.
- **Smaller coins:** if the asymmetry is real, the scale cuts the position more after gains than after losses. That works against momentum. The evidence is weak coin by coin, as the section above says.
- **Any coin:** total volatility doesn't separate gains from losses. A scale on downside volatility would. The paper tests no scaling rule, so it doesn't show that such a scale would do better.

**The rules here that it touches.** Seven registered crypto rules set a `target_volatility`:

- `crypto-vol-managed`
- `crypto-vol-managed-trend`
- `crypto-trend-ma-sized`
- `time-series-momentum-crypto`
- `time-series-momentum-crypto-blend`
- `bitcoin-momentum-180d-vol-target`
- `bito-vol-managed`

All seven trade only Bitcoin, Ether or a Bitcoin futures fund. These are the paper's exceptions, so its main result applies to none of them. No rule needs a change.

**The thesis of `crypto-vol-managed-trend`.** It quoted the abstract, and said that a volatility scale "cuts the position after rallies and not after falls". For its two coins, the full text doesn't support that. It supports the weaker premise that the leverage effect is missing, which is enough for the thesis's argument. The test refuted the thesis for another reason: the trend condition added nothing that can be measured.

**No follow-up issue.** The question for Bitcoin and Ether is answered as well as daily data allow. The question for smaller coins matters only when a rule scales one by volatility. Such a rule would first need data that keep the dead coins (`crypto-survivorship-bias.md`). Its thesis should then measure the asymmetry on its own coins, and not take it from this paper.
