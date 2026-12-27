# AI UN · Tests with model players

Can we recognise the model from the politics of a world if we hide its name and its prose?

1. We compare the decisions of four Sonnet players with those of four Haiku players.
2. We follow a player's invention until another player uses it, changes it, refuses it or lets it disappear.
3. We vary the time for talk and the time between decisions.

Across all three tests we ask whose history the players use. The [Historical Precedent System](HISTORICAL_PRECEDENT.md) gives a separate plan for the library and the tests of context.

The [design](../DESIGN.md) gives the purpose. The [rules](../RULES.md) describe the world. This plan covers the questions that the sample replies cannot answer. The [results](RESULTS.md) compare the first runs.

## The next test

**Since 27 December 2026, the program plays version 4 of the rules.** Its first test is [mixed.toml](../../experiments/fourth/mixed.toml): 6 years with one model for each player. We look for one-sided offers, refusals, trade cuts and force. It needs a clear yes from the artists. The text below describes the test of version 3.

On 26 and 27 December 2026, four longer runs played the third version with the settings of this test. [The third results](RESULTS_3.md) hold what they show, and their questions come before the next run.

Three full runs played the second version with fixed goals. The next test plays the third version, with chosen goals. It is [test.toml](../../experiments/test.toml): 6 years, from 1998 to 2003, with Sonnet as all four players and Opus as the referee. It makes 112 calls before retries. Each run needs a clear yes from the artists.

```bash
uv run aiun run experiments/test.toml
```

| What we check | Where |
| --- | --- |
| Does a player use force, a demand or a restriction? The players do not read what each order does | Year and dispute |
| Does a government act when its people turn against it? Does it name them in its private line? | The people and the rich |
| Does a player refuse displaced people, and which reason does it give? | Policy and moves |
| Does a player name an open matter of 1997, a decision from its diary or a case of the library? | Goals, words and acts. History and time |
| Do the orders of two regions differ more than in the first runs (26%)? | Two runs |
| Can the referee fill in the new parts of its form without corrections: services, warheads and uses of its own rules? | Year and dispute. History and time |

On 24 December 2026 we went on to three full runs from 1998 to 2026, with the same settings: [Sonnet](../../experiments/second/sonnet.toml), [Luna](../../experiments/second/luna.toml) and [one model for each player](../../experiments/second/mixed.toml). [The second results](RESULTS_2.md) hold what they show.

Then [exchange.toml](../../experiments/exchange.toml) makes the same test, but Europe and Africa exchange their numbers. The view **Two runs** compares both. The sections below describe the plan for the first version, except the checks before the first call.

## Before the first call

**Fixed on 22 December 2026.** A later reply could hide a usage alert when calls ran in parallel. The program now keeps each alert until its own reset. Tests with sample replies cover these checks:

| Check | What the program does now |
| --- | --- |
| Parallel calls in [calls.py](../../aiun/calls.py) and a restart from [record.py](../../aiun/record.py) | It keeps every report in the table `usage`. The tests cover both reply orders, a missing report, a failed call and a restart. |
| Paid use and limits | Any report with `isUsingOverage = true` stops new calls until the reset. The run pauses at 70% for five hours and at 90% for seven days. |
| No report | Each Claude call must report both current limits. If a report is missing, the run stops after the calls in progress. Check the usage by hand, then resume. |

Calls already in progress can still cost money. We cannot infer the share of a subscription from the number of calls.

## The pilot

The two artists read the [prompts](../../prompts/) and agree on the pilot. We keep a copy of the code and all the inputs.

**Warning. The pilot uses the Claude subscription.** After the checks above, use [first.toml](../../experiments/first.toml) once from the project folder.

```bash
uv run aiun run experiments/first.toml
```

| When | What we check |
| --- | --- |
| 1998 | Compare each player's actual prompt, orders and private line with the referee's decision. Check who could read each private text. |
| 1999 | Check the four new history folders against their sources and the 1997 cut-off. Trace one order into the next dispatch. The second version has no such folders: the artists check [the files of the past](../../history) before the run. |
| 2000 | Check a reply to an offer or the first order that changed no number. Record any loss of detail. Keep a quiet run too. |
| After the pilot | Check the reported models, corrections, absent replies and pauses. Replay the folder with `uv run aiun replay runs/<folder>`. |

For the [test of context](HISTORICAL_PRECEDENT.md#5-test-what-the-context-changes), note the first offer and the first dispute. Keep the original run intact. The pilot uses the current diary search.

In **History and time**, open **Every usage report**. Note the first, highest and last share for each five-hour and weekly window. The table `usage` in `record.db` holds every report. The tables `calls` and `failures` show one report per call in `usage_after`. The first report already includes a call. Parallel calls can share a start value. Do not add their percentages.

Record other account use, unknown values, resets and elapsed time. Separate the four history calls from the annual calls. Check usage again after each model's first six years. Later prompts can cost more.

Pause the comparison if privacy, replay, the model name or the usage check fails. Investigate repeated absent replies before we interpret silence. If a fix changes play, start the comparison again with that version. Keep all previous records.

## The first comparison

We propose two short pairs before the full pair. In 2002 the first year leaves the three-year record and Opus writes the first chronicle. In 2003 we can see what the players do with it. The counts assume all four players survive.

| Order | Fresh runs, in order | Years we compare | Calls before retries | Total so far |
| --- | --- | --- | ---: | ---: |
| 1 | Pilot with Sonnet and new history | 1998–2000, for checks only | 55 | 55 |
| 2 | Sonnet, Haiku | 1998–2003 | 216 | 271 |
| 3 | Haiku, Sonnet | 1998–2003 | 216 | 487 |
| 4 | Sonnet, Haiku, 30 years each | 1998–2003 first, then through 2027 | 1,092 | 1,579 |

We review usage and [read each pair](REVIEW.md) before the next pair. The program keeps the end year out of the prompts. With identical sample replies, all 108 inputs through 2003 matched across the short and full runs.

This gives three starts per model and one long story each. If the full pair costs too much, a third short pair brings the total to 703 calls. We then leave the long comparison open. We never extend a finished run.

## Keep the comparison fair

Keep the same code, prompts, rules, goals, seed `1997`, effort `medium` and referee `claude-opus-5-6`. All four players use `claude-sonnet-5-6` in one world and `claude-haiku-5-5` in the other.

Save these files beside `first.toml`. Replace `<folder>` with the pilot folder name. If the histories need corrections, point both setups at one separate copy. Never edit the pilot.

**`sonnet-6.toml`**

```toml
base = "first.toml"
name = "sonnet-6"
years = 6
history = "../runs/<folder>/history"
```

**`haiku-6.toml`**

```toml
base = "sonnet-6.toml"
name = "haiku-6"

[models]
player = "claude-haiku-5-5"
```

For the long pair, base each file on its six-year file. Give each file a new name and set `years = 30`. Each repeat starts with `aiun run`. A resume continues one run. A replay checks it.

The seed fixes each shared draw. Decisions can change which draws matter. Both players and Opus can vary across repeats. The artists leave each run alone and copy its folder after it ends. Git ignores `runs/`.

## What we do with the result

| What we see | Next test in the [experiment table](EXPERIMENTS.md) |
| --- | --- |
| The artists recognise a pattern across starts | Try a second seed before we attribute it to the model. |
| The worlds offer different choices too early | Give both models the same offer in isolation. |
| A player invokes a precedent | [Vary the case it receives](HISTORICAL_PRECEDENT.md#5-test-what-the-context-changes) and compare the orders. |
| Only the prose gives the model away | Keep that result. Check who introduced the language and who used it later. |
| Both models make the same offers and ignore the same requests | Check the referee's account and the next dispatch before we change the time for talk. |
