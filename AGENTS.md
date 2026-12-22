# AI UN: instructions for agents

This file is for an agent that runs the models or changes the code that calls them. [The design](docs/DESIGN.md) explains the project to human readers. [The README](README.md) has the commands. The players and the referee never see this file.

## Before a run with models

1. Get a clear yes from the artists for each run with models. Sample runs, replays and tests make no model call and need no yes.
2. Read [the checks before the first call](docs/IMPLEMENTATION_PLAN/README.md#before-the-first-call). Do not start a run while a check is open.
3. Make sure that the run file has the full model names, for example `claude-opus-5-6`. On 22 December 2026, the short names `opus` and `sonnet` gave version 5.5 and not 5.6.

## Usage limits

The runs use a personal Claude subscription. The account allows paid use above the limit.

1. **Read the limit from each reply.** `claude -p` with `--output-format stream-json --verbose` reports the used share of the five-hour limit and of the weekly limit. We checked this on 22 December 2026.
2. **Keep the early pause.** At 70% of the five-hour limit or 90% of the weekly limit, the program makes no more calls until the reset. It stops if the reset is more than 6 hours away. Resume the run after the reset.
3. **Check each window separately** if a run crosses a reset.
4. **Avoid paid use.** The program stops if any report gives `isUsingOverage` as true. It keeps each alert until its own reset, also after a restart. Do not change this to the latest report only, because parallel replies can arrive in any order. A report after a call cannot rule out a charge for that call.
5. **Do not continue without a report.** The program stops if the first reply does not show the limits.
6. **Keep the measurements.** The table `usage` holds every report, also from failed calls. The record holds the share before and after each call, the reset time, the model, the tokens and the time of each call.
7. **Keep the fixed text first in each prompt.** Later calls can then read it from the cache.

[first.toml](experiments/first.toml) holds the two limits. [calls.py](aiun/calls.py) applies them.

## Clean model calls

A model must get only our text. We tested both command-line tools on 22 December 2026, with a subscription login.

| Tool | Light models | Context by default (tokens) | Context when clean (tokens) | What still gets in |
| --- | --- | --- | --- | --- |
| `claude -p` | Sonnet, Haiku | 51,315 | 834 | The real date, the model name, the working folder, the operating system, the account email |
| `codex exec` | `gpt-6.2-sol`, `gpt-6-luna` | 16,692 | 352 | One tool that asks the user a question, which has no use in a script |

### Claude

The program uses `claude -p`. [models.py](aiun/models.py) has the full command.

1. Keep these flags: `--safe-mode`, `--system-prompt`, `--tools ""`, `--setting-sources project,local`, `--strict-mcp-config`, `--disable-slash-commands` and `--no-session-persistence`.
2. Do not remove `--safe-mode`. We added it after the test, because an installed plugin put its own text into a call.
3. Start each call from an empty folder with a neutral name. The model sees the name of the folder.

### Codex

The program cannot use `codex exec` yet. A later version needs these four parts:

1. A separate home folder with its own login, `CODEX_HOME=~/.codex-aiun`. This removes the personal file `AGENTS.md`. Do not read or copy the login file.
2. The setting `web_search="disabled"`. Without it, the agents have web access and can look up the real future.
3. A reduced model catalogue file, set with `model_catalog_json`. This removes the clock, the code tools and a text about agent teams.
4. All optional features off, and our own text in `model_instructions_file`.

[The first context file](https://github.com/herdofsheep/AI_UN/blob/e383b99/docs/CONTEXT.md#codex) has every setting of the test. With these settings, both GPT models answered that they have no tool to find today's date.
