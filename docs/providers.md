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

## Merge

A run by another model lands its PR as a run by Claude does: the auto-merge workflow merges it when every check passes. The maintainer decided this on 2026-12-02. The PR body names the driver, so a person can find these PRs later.

## What records the driver

- `OFO_DRIVER` holds `<provider>/<model>` during the run.
- The draw ledger adds a `driver` field to the draw (`registry/draws/<id>.json`).
- The PR body starts with `Driver: <provider>/<model>`.
- The loop's summary line gives `driver=<provider>/<model>` and `cost=unpriced`, because Claude Code prices each model as an Anthropic model.

## The Antigravity CLI

`scripts/agent_loop.sh <skill> --cli agy` runs each run with `agy`, the Antigravity CLI, in place of Claude Code:

```bash
agy models                                                           # the models of your account
scripts/agent_loop.sh land-experiment --cli agy                  # the model with quota left
scripts/agent_loop.sh land-experiment --cli agy --model gemini-4-neon-high
```

- The script finds `agy` on `PATH`, then at `~/.gemini/bin/agy`. Set `AGY` to use another path.
- With no `--model`, `scripts/agy_model.py` chooses the model before each run. It reads `agy usage` and `agy models`. It takes the first model whose quota group has quota left in each window. The order is `AGY_MODELS` (names separated by spaces), else `gemini-4-neon-high` and `claude-opus-5-5-high`, then the rest of `agy models`. So a run uses a Claude model while the Gemini quota is empty, and a Gemini model again after the quota resets. With no quota left, the loop stops with exit code 3 and says when each group resets.
- It runs `agy -p "<prompt>" --output-format stream-json`. The prompt is the same as for Claude: follow the skill's file in this session.
- `token_usage.py` reads `agy`'s own events. It shows each tool step and each text step, and keeps the result in the same form as Claude's. The summary line gives `driver=agy/<model>` and `cost=unpriced`.
- `OFO_DRIVER` is `agy/<model>`, as for another provider.

`--permission-mode` maps to `agy`'s flags:

| `--permission-mode` | `agy` flag | What it does |
| --- | --- | --- |
| `bypass` (the default for `agy`) | `--dangerously-skip-permissions` | `agy` runs every tool call with no review. |
| `auto` | `--mode auto` | Some accounts don't have this mode. Then `agy` warns and asks for review of some tool calls, which a run with no person can't give. |
| `default` | none | `agy`'s own review mode. |
| any other, such as `plan` | `--mode <mode>` | |

The maintainer chose `bypass` as the default on 2026-12-02, because this account has no `--mode auto`.

`next-issue` reads issues, and anyone can open an issue. So with Claude Code the loop refuses `bypass` and `bypassPermissions` for `next-issue`, also when given after `--` as `--dangerously-skip-permissions` (#1528).

With `agy`, `next-issue` also runs with `bypass` by default. The maintainer decided this on 2026-12-03. Without `--mode auto`, `agy`'s sandbox can't read the worktree's `.git` (it is in the main checkout) or reach the network, so `git`, `gh`, Linear and the tests run outside it. `agy` denies each such command when no person is there, and the run ends with its work half done and uncommitted, which stops the loop. The cost: text in an issue can lead `agy` to run commands that no one reviews, with the maintainer's `gh` session and the keys in `AGENT_KEYS`.

## The keys a run gets

The loop exports from `.env` into a run only the keys in `AGENT_KEYS`, in `scripts/agent_loop.sh`: Linear's key and the data sources' keys, which the skills' scripts read. A run gets no other key from `.env`. `scripts/provider.py` reads the provider's key from `.env` itself, as above. A key that the shell exported before the loop started still reaches the run.

`--provider` and `--max-budget-usd` work only with Claude Code, so the script refuses them with `--cli agy`. `agy usage` shows how much quota is left.

## Data sent to the provider

A run sends what it reads to the provider: the repository's files, command output and backtest results. The repository is public. But stored series may include Alpha Vantage data, whose terms allow personal, non-commercial use only (`docs/literature/alpha-vantage.md`). Decide before a run whether those terms allow it.
