---
name: rebuild-graph
description: Rebuild the dependency graph locally from the Modal Volume, append its edges and trial rows to the Volume, and commit registry/graphs/all.json. Use for any "Rebuild the dependency graph (<YYYY-MM>)" issue.
---

# Rebuild the dependency graph

The `all` dependency graph is rebuilt locally when `registry/graphs/all.json` is missing or more than 30 days old (#1512). It no longer runs on Modal because Granger and PCMCI over every ticker exceed the scheduled timeout.

## Procedure

1. **Stage only the members' folders outside the repository.** The graph reads only the datasets in `open_familyoffice/panel.py` (`READ`, currently `yahoo-finance` and `fred`). Copy those folders from the Modal Volume into a temporary staging store:

   ```bash
   STAGE=$(mktemp -d /tmp/ofo-graph-build-XXXXXX)
   mkdir -p "$STAGE/observations"
   uv run modal volume get open-familyoffice-data observations/yahoo-finance "$STAGE/observations/"
   uv run modal volume get open-familyoffice-data observations/fred "$STAGE/observations/"
   ```

   Never stage data inside the repository or commit raw observations.

2. **Run the build locally with live progress.** Never run it silently (#1120). Send unbuffered output to a log file and watch that progress moves:

   ```bash
   mkdir -p logs
   OMP_NUM_THREADS=1 MKL_NUM_THREADS=1 OPENBLAS_NUM_THREADS=1 PYTHONUNBUFFERED=1 \
     uv run open-familyoffice graph \
     --store "$STAGE" \
     --record registry/graphs/all.json \
     2>&1 | tee logs/graph-build.log
   ```

   Granger runs in parallel across all cores (`open_familyoffice/granger_pool.py`), saves its edges as soon as it ends (#1510), and screens PCMCI's members (#1511). The `--record` flag updates `registry/graphs/all.json` after each method completes. While the run lasts, post hourly `**Progress**` updates on the issue (`work-an-issue`).

3. **Append the build to the Modal Volume.** The hourly tick and auto-evaluation write to strategy files under `trials/`. Never overwrite the `trials/` directory or replace earlier graph versions. Run the safe uploader, which reads the current `graphs/all.jsonl` and `trials/graph-all.jsonl` from the Volume, renumbers new trial rows, appends both, and uploads only those two files:

   ```bash
   uv run python scripts/upload_graph.py "$STAGE"
   ```

   Check that the command prints the appended edge and trial counts and exits 0. Then remove `"$STAGE"`.

4. **Commit the record and land the PR.** Commit `registry/graphs/all.json` and a changelog fragment (`changelog.d/<issue>.changed.md`) on the issue's branch. Put each method's edge count, usable count, and duration in the PR body and in the `**Shipped**` comment. Once the PR merges to `main`, the deploy job copies `graphs/all.jsonl` from the Volume and publishes the new graph on the site.
