"""Names that vulture reports as unused, but that a project calls: the package's public API.

The template has no research code of its own, so its public functions, such as the figure
helpers and the CLI commands a project mounts, have no caller here. Written with
``vulture labinacan scripts --make-whitelist``.
"""

# ruff: noqa
_.handle_starttag  # unused method (scripts/check_site_links.py:37)
_.MAX_WORDS  # unused attribute (scripts/ste_prose.py:62)
# The units' fields that only the page templates read (templates/_*.html).
_.provider  # unused variable (open_familyoffice/units.py)
_.access  # unused variable (open_familyoffice/units.py)
_.symbol  # unused variable (open_familyoffice/units.py)
_.market  # unused variable (open_familyoffice/units.py)
_.venue  # unused variable (open_familyoffice/units.py)
_.currency  # unused variable (open_familyoffice/units.py)
_.horizon  # unused variable (open_familyoffice/units.py)
_.multiplier  # unused variable (open_familyoffice/units.py): templates/_ticker.html
_.months  # unused variable (open_familyoffice/units.py): templates/_ticker.html
_.roll  # unused variable (open_familyoffice/units.py): templates/_ticker.html
_.trigger  # unused variable (open_familyoffice/costs/contracts.py): templates/_ticker.html (#464)
_.style  # unused variable (open_familyoffice/units.py): templates/_ticker.html
_.contract  # unused variable (open_familyoffice/units.py): templates/_ticker.html
_.tick  # unused function (scripts/modal_app.py): Modal runs it on its schedule
# The proper scoring rules (#109): the harness (#87) and the verdict (#12) will call them.
_.brier  # unused function (open_familyoffice/evaluation/stats/scoring.py)
_.log_score  # unused function (open_familyoffice/evaluation/stats/scoring.py)
_.quantile_score  # unused function (open_familyoffice/evaluation/stats/scoring.py)
_.interval_score  # unused function (open_familyoffice/evaluation/stats/scoring.py)
_.compare  # unused function (open_familyoffice/evaluation/stats/scoring.py)
# The evaluation unit (#6): the harness (#87) and the verdict (#12) will write and read it.
_.evaluate  # unused method (open_familyoffice/store/store.py)
_.evaluations  # unused method (open_familyoffice/store/store.py)
_.to_dict  # unused method (open_familyoffice/evaluation/evaluation.py)
_.from_dict  # unused method (open_familyoffice/evaluation/evaluation.py)
_.parameters  # unused variable (open_familyoffice/units.py): templates/_strategy.html
# The trial ledger (#7): the harness (#87) and the metrics (#8, #11) will call it.
_.Ledger  # unused class (open_familyoffice/evaluation/trials.py)
_.add  # unused method (open_familyoffice/evaluation/trials.py)
_.count  # unused method (open_familyoffice/evaluation/trials.py)
_.sharpes  # unused method (open_familyoffice/evaluation/trials.py)
_.matrix  # unused method (open_familyoffice/evaluation/trials.py)
# The costs and tax regimes (#9): the harness (#87) will charge and tax every evaluation.
_.after_tax  # unused function (open_familyoffice/costs/tax.py)
_.VENUES  # unused variable (open_familyoffice/costs/costs.py)
_.SOURCINGS  # unused variable (open_familyoffice/costs/costs.py)
_.sourcing  # unused variable (open_familyoffice/costs/costs.py, open_familyoffice/costs/tax.py)
_.round_trip  # unused method (open_familyoffice/costs/costs.py)
_.settle  # unused method (open_familyoffice/costs/costs.py)
_.carry  # unused method (open_familyoffice/costs/costs.py)
# The metrics (#8): the harness (#87) and the verdict (#12) will call them.
_.sharpe  # unused function (open_familyoffice/evaluation/stats/metrics.py)
_.psr  # unused function (open_familyoffice/evaluation/stats/metrics.py)
_.dsr  # unused function (open_familyoffice/evaluation/stats/metrics.py)
_.sortino  # unused function (open_familyoffice/evaluation/stats/metrics.py)
_.max_drawdown  # unused function (open_familyoffice/evaluation/stats/metrics.py)
_.cvar  # unused function (open_familyoffice/evaluation/stats/metrics.py)
_.capital_efficiency  # unused function (open_familyoffice/evaluation/stats/metrics.py)
_.bootstrapped  # unused function (open_familyoffice/evaluation/stats/metrics.py)
_.min_track_record  # unused function (open_familyoffice/evaluation/stats/metrics.py)
# The splitters (#10): the harness (#87) will call them.
_.purged_kfold  # unused function (open_familyoffice/evaluation/stats/splits.py)
_.walk_forward  # unused function (open_familyoffice/evaluation/stats/splits.py)
_.cpcv  # unused function (open_familyoffice/evaluation/stats/splits.py)
_.cpcv_paths  # unused function (open_familyoffice/evaluation/stats/splits.py)
# The overfitting and selection tests (#11): the harness (#87) and the verdict (#12) will call them.
_.pbo  # unused function (open_familyoffice/evaluation/stats/overfitting.py)
_.sensitivity  # unused function (open_familyoffice/evaluation/stats/overfitting.py)
_.spa  # unused function (open_familyoffice/evaluation/stats/selection.py)
_.stepm  # unused function (open_familyoffice/evaluation/stats/selection.py)
_.stationary  # unused function (open_familyoffice/evaluation/stats/bootstrap.py)
_.beats  # unused variable (open_familyoffice/evaluation/stats/overfitting.py)
_.best_z  # unused variable (open_familyoffice/evaluation/stats/overfitting.py)
_.best_neighbours  # unused variable (open_familyoffice/evaluation/stats/overfitting.py)
_.p_value  # unused variable (open_familyoffice/evaluation/stats/selection.py)
_.recentred  # used by spa (open_familyoffice/evaluation/stats/selection.py)
# The spread estimate (#255): the backtest harness (#87) will call it.
_.monthly  # unused function (open_familyoffice/costs/spreads.py)
_.lagged  # unused function (open_familyoffice/costs/spreads.py)
_.fill  # unused function (open_familyoffice/costs/spreads.py)
_.two_day  # unused function (open_familyoffice/costs/spreads.py): one pair's estimate, for checks by hand
# The Sharpe difference test (#238): the harness (#87) and the verdict (#12) will call them.
_.bootstrap_test  # unused function (open_familyoffice/evaluation/stats/sharpe_test.py)
_.calibrate_block  # unused function (open_familyoffice/evaluation/stats/sharpe_test.py)
# The verdict (#12): the harness (#87) will call it.
_.judge  # unused function (open_familyoffice/evaluation/verdict.py)
_.PROTOCOL_VERSION  # unused variable (open_familyoffice/evaluation/verdict.py): scripts/changelog.py reads its line
# The dataset and venue flags (#231): the templates show them, and the harness (#87) will read them.
_.survivorship  # unused variable (open_familyoffice/units.py)
_.regulated  # unused variable (open_familyoffice/units.py)
# Corporate actions (#272): the harness (#87) and the data checks (#181) will call them.
_.total_returns  # unused function (open_familyoffice/data/markets/actions.py)
_.suspect_splits  # unused function (open_familyoffice/data/markets/actions.py)
_.records  # unused method (open_familyoffice/store/store.py)
# The independent-trial estimates (#89): the harness (#87) and the verdict (#12) will call them.
_.interpolated  # unused function (open_familyoffice/evaluation/stats/independence.py)
_.above_noise  # unused function (open_familyoffice/evaluation/stats/independence.py)
_.clustered  # unused function (open_familyoffice/evaluation/stats/independence.py)
_.cluster_returns  # unused function (open_familyoffice/evaluation/stats/independence.py)
_.sharpe_variance  # unused function (open_familyoffice/evaluation/stats/independence.py)
_.noise_edge  # used by above_noise (open_familyoffice/evaluation/stats/independence.py)
_.as_of  # unused method (open_familyoffice/store/store.py): the harness (#87) reads a series as it was known (#295)
# The harness (#87): the CLI's evaluate command calls it.
_.saw_future  # unused attribute (open_familyoffice/evaluation/harness.py)
# The calibration paper (#5): fields that asdict() writes and the SVG renderer reads.
_.experiment  # unused variable (scripts/calibrate_evaluator.py): written to results.jsonl
_.motion  # unused attribute (scripts/paper_figures.py): Figure.render reads it
# The tearsheet (#236, #1350): the templates read these.
_.series  # unused variable (open_familyoffice/evaluation/evaluation.py)
_.underwater  # unused variable (open_familyoffice/site/tearsheet.py)
_.equity  # unused variable (open_familyoffice/site/tearsheet.py)
_.fan  # unused variable (open_familyoffice/charts/monte_carlo.py): templates/_tearsheet.html
# The haircut (#94): the harness (#87) and the verdict (#12) will call them.
_.haircut  # unused function (open_familyoffice/evaluation/stats/haircut.py)
_.hurdle  # unused function (open_familyoffice/evaluation/stats/haircut.py)
# The stress report (#219).
_.factor  # unused variable (open_familyoffice/evaluation/harness.py)
# CVaR with its error, for the verdict to report (#321).
_.cvar_estimate  # unused function (open_familyoffice/evaluation/stats/metrics.py)
_.dsr_trials  # unused function (open_familyoffice/evaluation/stats/independence.py): for the DSR (#325)
# The inverse-volatility benchmark (#332).
_.vol_window  # unused variable (open_familyoffice/evaluation/harness.py)
# New Zealand FIF tax, for an evaluation under the nz regime (#253).
_.after_fif  # unused function (open_familyoffice/costs/nz_fif.py)
# statsmodels' models behind guards against look-ahead, for the dependency graph and regimes (#315).
_.TWO_SIDED  # unused variable (open_familyoffice/graph/econometrics.py): the test of imports reads it
_.granger  # unused function (open_familyoffice/graph/econometrics.py)
_.regimes  # unused function (open_familyoffice/graph/econometrics.py)
_.diagnostics  # unused function (open_familyoffice/graph/econometrics.py)
_.autocorrelation  # unused variable (open_familyoffice/graph/econometrics.py)
_.clustering  # unused variable (open_familyoffice/graph/econometrics.py)
_.normality  # unused variable (open_familyoffice/graph/econometrics.py)

# The part of modal.Volume that the deploy's copy of the store uses (#300).
recursive  # unused variable (scripts/store_from_volume.py): Volume.listdir's keyword, in a Protocol
local_file  # unused variable (scripts/upload_graph.py): UploadBatch.put_file's arg, in a Protocol
force  # unused variable (scripts/upload_graph.py): Volume.batch_upload's keyword, in a Protocol

# The dependency graph (#187): the first graph's build and the strategies' edges will call them.
_.usable  # unused property (open_familyoffice/graph/graph.py)
_.granger_edges  # unused function (open_familyoffice/graph/graph.py)
_.save_graph  # unused method (open_familyoffice/store/store.py)
_.graph  # unused method (open_familyoffice/store/store.py)
_.drawn_at  # unused variable (open_familyoffice/draw.py): the ledger records it (#610)
# A release's agency, which its assumed time of day rests on (#577).
_.publisher  # unused variable (open_familyoffice/data/macro/releases.py)
# Where a graph's label sits, which templates/_graph.html reads (#429).
_.lx  # unused variable (open_familyoffice/site/site.py)
_.ly  # unused variable (open_familyoffice/site/site.py)
_.insider  # unused method (open_familyoffice/rules/feed.py, open_familyoffice/strategies/__init__.py): interpreter getattr (#908)
_.earnings  # unused method (open_familyoffice/rules/feed.py, open_familyoffice/strategies/__init__.py): interpreter getattr (#915)
_.at_release  # unused function (open_familyoffice/data/filings/earnings.py): point-in-time release surprise (#915)
_.schema  # unused function (open_familyoffice/rules/expr.py): builds registry/strategy.schema.json (#643)
# Point-in-time futures continuation and contract-level market wiring, ready for a paid feed (#898).
_.continuous  # unused function (open_familyoffice/costs/futures.py)
_.with_series  # unused function (open_familyoffice/costs/futures.py)
_.differs  # unused property (open_familyoffice/site/tearsheet_view.py): templates/_tearsheet.html reads it (#960)
_.a_year  # unused variable (open_familyoffice/site/unit_index.py): templates/_unit_index.html reads it (#1056)
_.time_in_market  # unused variable (open_familyoffice/site/unit_index.py): templates/_unit_index.html reads it (#1344)
_.__getattr__  # unused function (open_familyoffice/cli.py): PEP 562 command lookup (#1088)
# Judging a return forecast against the prevailing mean, tested now, reported by #1310 (#551).
_.prevailing_mean  # unused function (open_familyoffice/evaluation/stats/premium_forecasts.py)
_.oos_r2  # unused function (open_familyoffice/evaluation/stats/premium_forecasts.py)
_.cumulative_gain  # unused function (open_familyoffice/evaluation/stats/premium_forecasts.py)
_.clark_west  # unused function (open_familyoffice/evaluation/stats/premium_forecasts.py)
_.swatch  # unused property (open_familyoffice/site/tearsheet_members.py): templates/_tearsheet.html
_.varies  # unused property (open_familyoffice/site/tearsheet_members.py): templates/_tearsheet.html
_.noun  # unused property (open_familyoffice/site/ticker_index.py): templates/_tickers.html (#1364)
# A contract strategy's daily closes, tested now, read first by #1663's rule (#1496).
_.daily_closes  # unused function (open_familyoffice/betting/event_contracts.py)
# The FOMC overlay model's shift of the eves, which tests/test_fomc_overlay.py checks (#1856).
_.rotate  # unused function (scripts/fomc_overlay_model.py)
# Multi-story Damodaran DCF valuation and proper scoring public API (#800).
_.scenario_values  # unused variable (open_familyoffice/rules/dcf.py)
_.revenue_bucket  # unused function (open_familyoffice/rules/dcf.py)
_.score_stories  # unused function (open_familyoffice/rules/dcf.py)
# Research report fields read only by the ticker page and index templates (#1706).
_.written_date  # unused variable (open_familyoffice/research/reports.py): templates/_ticker.html
_.report_quarter  # unused variable (open_familyoffice/site/ticker_index.py): templates/_tickers.html
# Public Form 10 reader kept alongside _spinco_docs (#803, #880).
_.spinco  # unused function (open_familyoffice/data/filings/spinoffs.py)
# Each source country's statutory rate and how its relief comes, the record that its borne
# rates rest on (#2475). The tests read them, and the reclaim is statutory less borne.
_.statutory  # unused variable (open_familyoffice/withholding/__init__.py)
_.refund  # unused variable (open_familyoffice/withholding/__init__.py)
_.isin  # unused variable (open_familyoffice/offshore_funds/__init__.py): the record of HMRC's ISIN
# Causal SPRT sizing and graph motif public API (#3039).
_.MOTIF_KINDS  # unused variable (open_familyoffice/research/graph_motifs.py, #3039)
_.scale_series  # unused function (open_familyoffice/sizing/sprt.py, #3039)
_.last_llr  # unused attribute (open_familyoffice/sizing/sprt.py, #3039)
# Only tests read it until #3492 reports it with the liquidity metrics (#699).
_.unimpacted  # unused variable (open_familyoffice/evaluation/runs.py)
happened  # event_catalogue.Event: a field of the catalogue's rows, written by asdict (#3729)
skip_if_exists  # storage/run_lock.py: a parameter of the Entries protocol, which modal.Dict defines (#3624)
pytest_collectreport  # a pytest hook (scripts/mutation_stages.py, #3821)
_.visit_AnnAssign  # ast.NodeVisitor calls it by its name (open_familyoffice/phases/code_names.py, #4233)
