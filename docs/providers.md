# Loops driven by other providers' models

`scripts/agent_loop.sh` can run `land-experiment` and `next-issue` with a model from a provider other than Anthropic. This page follows open-interpretability's `docs/providers.md`.

```bash
python3 scripts/provider.py list                              # each profile, its model, and whether its key is found
scripts/agent_loop.sh land-experiment --provider deepseek     # or muse, or zai
```

## How it works

Each provider has an Anthropic-compatible API. So Claude Code needs only environment variables, and the skills, the tools and `context: fork` work as with Claude. `scripts/provider.py exec <name> -- claude ...` sets them for one run:

- the API's address, the key and the model names, from `scripts/providers.toml`.
- the profile's own settings, such as tool search off for DeepSeek and Muse.

| Profile | Model | API | Key |
| --- | --- | --- | --- |
| `deepseek` | `deepseek-flash[1m]`, with `deepseek-flash` for subagents | `https://api.deepseek.com/anthropic` | `DEEPSEEK_API_KEY` |
| `muse` | `muse-spark-1.3-contributor` | `https://api.meta.ai` | `MUSE_API_KEY` |
| `zai` | `glm-5.3-flash[1m]` | `https://api.z.ai/api/anthropic` | `ZAI_API_KEY` |

## Keys

The script reads the key from the environment variable first. Then it reads `.env` in this folder, then the main checkout's `.env`. Last, it reads the macOS keychain entries in the profile:

```bash
security add-generic-password -s open-familyoffice-deepseek -a "$USER" -w   # asks for the key
```

The key goes only into the environment of the run. Nothing prints it or writes it to a file. The script also removes `ANTHROPIC_API_KEY` from that environment. Claude Code sends that key to the address in `ANTHROPIC_BASE_URL`, and the address is now the other provider's.

## Review before merge

A person reviews each run by another model before its PR merges:

- `scripts/provider.py` puts `scripts/driver_bin` first on `PATH`. Its `gh` opens each PR as a draft, and it refuses `gh pr merge` and `gh pr ready`.
- The auto-merge workflow skips a draft, and so does CI.
- The skills put `Driver: <provider>/<model>` in the PR body, and end the `RESULT:` line with "left as a draft for review".
- To accept the work, run `gh pr ready <number>`. Then CI runs, and the auto-merge workflow merges the PR when every check passes.

## What records the driver

- `OFO_DRIVER` holds `<provider>/<model>` during the run.
- The draw ledger adds a `driver` field to the draw (`registry/draws/<id>.json`).
- The PR body starts with `Driver: <provider>/<model>`.
- The loop's summary line gives `driver=<provider>/<model>` and `cost=unpriced`, because Claude Code prices each model as an Anthropic model.

## Data sent to the provider

A run sends what it reads to the provider: the repository's files, command output and backtest results. The repository is public. But stored series may include Alpha Vantage data, whose terms allow personal, non-commercial use only (`docs/literature/alpha-vantage.md`). Decide before a run whether those terms allow it.
