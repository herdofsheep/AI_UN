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
7. **Keep the fixed text first in each prompt.** Later calls can then read it from the cache. The dispatch must stay the same in all calls of a player in one year. A text that changes during the year goes into the prompt below it.

[first.toml](experiments/first.toml) holds the two limits. [calls.py](aiun/calls.py) applies them.

## The library

The players have no internet access. Agents that help us do not ask Wikipedia page by page either. On 24 December 2026, Wikipedia refused our requests two times, because we sent too many.

1. **Search the pages on this computer first.** `library/raw/` holds full pages, for example: `zgrep -l "land reform" library/raw/*.gz`. These pages speak of the years after 1997 too, so no player may read them.
2. **To add a page,** write its title into [pages.toml](library/pages.toml) with the number 0. Then run `uv run aiun library library/pages.toml`. It asks Wikipedia only for pages that are not here yet, slowly and one time.
3. **A player reads `library.db` only.** The program builds this file from the pages. It takes out each sentence that names a later year than 1997, stands beside a later year, has no date or speaks in the present tense. It also finds names and words from later years by itself, and it takes these sentences out too. The row `later_words` in [pages.toml](library/pages.toml) adds what it does not find. [library.py](aiun/library.py) has the rules.
4. Git holds the list with the revision number of each page, and not the pages. The same list gives the same library on each computer.

## Clean model calls

A model must get only our text. We tested both command-line tools on 22 December 2026, with a subscription login. Muse Ember is an exception: see [Muse](#muse).

| Tool | Light models | Context by default (tokens) | Context when clean (tokens) | What still gets in |
| --- | --- | --- | --- | --- |
| `claude -p` | Sonnet, Haiku | 51,315 | 834 | The real date, the model name, the working folder, the operating system, the account email |
| `codex app-server` | `gpt-6.2-sol`, `gpt-6-luna` | 16,692 | 362 | One tool that asks the user a question, which has no use in a script |

### Claude

The program uses `claude -p`. [models.py](aiun/models.py) has the full command.

1. Keep these flags: `--safe-mode`, `--system-prompt`, `--tools ""`, `--setting-sources project,local`, `--strict-mcp-config`, `--disable-slash-commands` and `--no-session-persistence`.
2. Do not remove `--safe-mode`. We added it after the test, because an installed plugin put its own text into a call.
3. Start each call from an empty folder with a neutral name. The model sees the name of the folder.
4. Keep the setting `FORCE_PROMPT_CACHING_5M=1`. Without it, the tool keeps each prompt in the cache for one hour. That costs 2 times the input price, and five minutes cost 1.25 times. The calls of one player in one year follow within five minutes.

### Codex

The program uses `codex app-server` and not `codex exec`, because only the server reports the model and the usage limit. The class `Codex` in [models.py](aiun/models.py) has every setting. Each part has a reason:

1. A separate home folder with its own login, `CODEX_HOME=~/.codex-aiun`. This removes the personal file `AGENTS.md`. Do not read or copy the login file.
2. The setting `web_search="disabled"`. Without it, the agents have web access and can look up the real future.
3. A reduced copy of the tool's list of models, set with `model_catalog_json`. This removes the clock, the code tools and a text about agent teams.
4. All features off, and our own system text in `baseInstructions`.

On 23 December 2026, both GPT models answered that they have no date and no tool to find it.

The ChatGPT subscription had a weekly limit only, and no credits. Without credits, it cannot continue as paid use. So a GPT reply with no usage report does not stop a run.

### Muse

Muse Ember 1.1 is free through Conductor, but only a chat of Conductor can use it. So these calls are **less clean** than the others. The class `Muse` in [models.py](aiun/models.py) and the files in [aiun/room](aiun/room) do the work.

1. **What gets in.** Each child of the chat gets about 45,000 tokens of instructions for a coding tool, the real date, the name of the working folder and the personal file `~/.claude/CLAUDE.md`. It has tools for the web, files and commands, and we cannot take them away.
2. **What the program checks.** It reads the log of each child in `~/.local/share/muse/sessions`. A reply counts only if the child read each line of the request, wrote the reply and used no other tool. If not, the call is a failure, and the program asks again.
3. **No limits are reported.** A Muse reply has no usage report. The referee still has one.

To prepare a run:

1. The user accepts the Meta terms in the model picker of Conductor. An agent cannot do this.
2. Make a new workspace in Conductor and remove all files of this repo from it, so that no child reads `AGENTS.md`. The local branch `empty-room` has no files of the project: `git switch empty-room`. Then copy `next.py` and `keeper.js` from `aiun/room` into the workspace.
3. Start a new Muse chat in this workspace with medium effort. Ask it to run `keeper.js` with its workflow tool and to change nothing.
4. Start the run with the path of the workspace: `AIUN_ROOM=<path> uv run aiun run experiments/third/ember.toml`.
5. One workflow can start 1,000 children at most, and the script stops at 960. If the script ends before the run, start it again in a new chat. The requests wait for 30 minutes.
6. After the run, make an empty file `rooms/END` in the workspace. The workflow then ends.
