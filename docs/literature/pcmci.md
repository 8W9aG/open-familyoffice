# Detecting and Quantifying Causal Associations in Large Nonlinear Time Series Datasets (PCMCI)

**Citation.** Jakob Runge, Peer Nowack, Marlene Kretschmer, Seth Flaxman and Dino Sejdinovic. Runge was at the German Aerospace Center, Jena, and Imperial College London. Nowack and Flaxman were at Imperial, Kretschmer at the Potsdam Institute for Climate Impact Research, and Sejdinovic at the Alan Turing Institute and Oxford. "Detecting and quantifying causal associations in large nonlinear time series datasets". *Science Advances* 5(11), eaau4996, 27 November 2019. [doi.org/10.1126/sciadv.aau4996](https://doi.org/10.1126/sciadv.aau4996). Open access, CC BY 4.0. Preprint: [arXiv:1702.07007](https://arxiv.org/abs/1702.07007). Code: [Tigramite](https://github.com/jakobrunge/tigramite), a Python package. The James S. McDonnell Foundation, the Turing Institute (EPSRC), Imperial College and Germany's BMBF funded the work, and the authors declare no competing interests.

**Status.** **Used.** `graph.pcmci_edges` (#428) runs PCMCI with ParCorr through Tigramite, beside the Granger edges of the dependency graph (#187). Its edges are predictive, not causal (`graph.METHODS`). PCMCI+ and LPCMCI aren't used yet.

**Read.** Read on 2026-11-28 through a subagent, which read the whole published main text, from PubMed Central, in the authors' own words. The published supplement failed to load, so it read the supplement of arXiv v2 (June 2018) instead. It read that supplement's tests, model setup, algorithms and Tables S2 and S3. That supplement's numbering differs from the published one. It also read Tigramite's README and source for the defaults, and the abstracts of PCMCI+ and LPCMCI. No figure was seen as an image, so the boxplots' values are unread. I checked the quotes below against the text.

## Summary

**Claim.** Plain Granger tests on many autocorrelated series lose power fast as series are added, and other methods either miss links or don't control false positives. PCMCI controls false positives near the chosen level and keeps high power with many variables, for linear and nonlinear dependence.

**Method.** Two steps, for each target series:

- **PC1, condition selection.** A variant of the PC algorithm removes candidate parents at a liberal level $\alpha_{PC}$. It keeps a small set that includes the true parents "with high probability", along with some false ones.
- **MCI, the momentary conditional independence test.** Each lagged link from series $i$ to series $j$ is tested given the parents of $j$ and the parents of $i$ at the lag. Conditioning on the driver's own past "accounts for autocorrelation", which the authors show keeps false positives at the chosen level.
- **The conditional-independence test.** A linear partial correlation (ParCorr), or nonlinear tests: Gaussian-process distance correlation (GPDC) and conditional mutual information (CMI).
- **The settings.** The authors advise setting the largest lag, $\tau_{max}$, "rather large". The level $\alpha_{PC}$ is chosen by AIC for ParCorr. The final level $\alpha$ was 5% in the simulations and 1% in the real examples.

**Findings, as the source reports them.**

| Setting | Number | Value |
| --- | --- | --- |
| Granger (FullCI), linear, T = 150 | power at N = 5, and at N = 20 | about 80%, 40% |
| PCMCI, linear, N = 10, T = 150 | links with power above 70% | 99% |
| An El Niño link with distractors, FullCI | power with one extra variable, with six more | 53%, 40% |
| The same, PCMCI | power with every set of distractors | above 80% |
| All causal methods, linear, T = 150 | false positives | "around or below the chosen 5%" |
| Experiments | series lengths | 150 to 1,000 |

The authors write that "Causal Sufficiency is probably the strongest assumption". In real data, "care should be taken with a causal interpretation of direct links". They give "no finite sample consistency results" for the choice of $\alpha_{PC}$. They report that PCMCI copes with nonstationarity better than Lasso and PC, but that an unknown shared trend can still produce false links.

**Later methods.** PCMCI+ (Runge, 2020) adds links within one time step. LPCMCI (Gerhardus & Runge, 2020) drops causal sufficiency and allows hidden common drivers, and keeps "false positives at the desired level", by its abstract.

## Where the claims go beyond the evidence

**The evidence is simulated, and the simulations meet the assumptions.** The test models are linear or mildly nonlinear autoregressions with Gaussian noise. Every common driver is observed, and the series are stationary by construction. The authors dropped any model that failed a unit-root test. So the false-positive control is shown where the assumptions hold, not in data like markets, which break several of them.

**No correction for the number of links tested.** A graph of N series up to $\tau_{max}$ lags tests $N^2 \tau_{max}$ links. The authors offer a Benjamini–Hochberg option, but "we did not control the false discovery rate" in the experiments. Each link is held at 5%, so a large graph will hold many false links by chance.

**The level of the first step is a free choice.** The authors call $\alpha_{PC}$ "a hyperparameter" with no finite-sample guidance. Too small a value raises false positives, and too large a value lowers power.

**Real examples can't be checked.** The climate and heart-rate examples recover known physical links, which is a useful check. But no ground truth exists for the other links in them.

**Credit.** The authors state their assumptions plainly, call causal sufficiency the weakest, and warn against causal reading of real-data links. They note that the absence of a link "relies on weaker assumptions" than its presence. They release the method as code.

## Use in this repo

**PCMCI fits #187 better than feature importances.** The maintainer's post (`economic-causality.md`) reads predictive importance as cause. PCMCI tests each lagged link given the other series' pasts, and controls the false-positive rate per link. An edge from it can record a lag, a strength (the MCI statistic, a partial correlation for ParCorr) and a p-value. That is what #187 asks an edge to record.

**Market and macro data break its assumptions in known ways.**

- **Hidden common drivers.** Rates, the dollar and risk appetite drive many series at once, and a graph of 33 series won't hold every driver. LPCMCI is built for this, and #187 should prefer it, or treat PCMCI's edges as candidates only.
- **Nonstationarity.** Prices and many macro series have trends and unit roots. They must become returns, differences or anomalies first, as the authors did for climate data. That changes what a link means: a link between returns, not levels.
- **Effects within one period.** Daily prices react to each other on the same day. PCMCI's 2019 form can't direct such links, and PCMCI+ can.
- **Regimes.** A link that holds in calm markets may break in a crisis. Tigramite has a regime variant, RPCMCI, which #233–#235 bear on.

**Mixed frequencies are not handled.** The paper treats one sampling interval. Monthly macro series and daily prices must be put on one frequency first, the slowest of each pair. Each macro value enters only from the day after its release (`Store.as_of`, #295). That leaves few observations. Ten years of monthly data gives 120, below the paper's smallest experiment, 150.

**Count the search, and test out of sample.** A graph's links are a search, and their per-link 5% level doesn't hold for the graph. The trial ledger (#7) should count the $N^2 \tau_{max}$ tests, and #187 should apply the Benjamini–Hochberg option or a stricter level. Then each edge should be checked for a stable sign in separate periods and in a held-out period, as `economic-causality.md` sets out. The calibration paper (`papers/evaluator-calibration/`) shows how correlated tests can pass a per-test level by chance.

**Granger tests stay as a baseline.** `time-series-analysis.md` covers Granger causality with HAC errors. For a small graph, under five series, the paper finds plain Granger tests about as powerful. #187 can report both, and flag where they disagree.

**What Tigramite would need.** It isn't a dependency. Adding it would bring numpy, scipy and scikit-learn, and the nonlinear tests are slow. The linear test (ParCorr) is the place to start. The issue that builds #187 should state which test, which $\tau_{max}$ and which levels it uses, as trials.
