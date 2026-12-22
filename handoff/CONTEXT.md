# AI UN: context for the implementation plan

You are the agent that writes the implementation plan. This file gives you what the design doc does not say. The date of this handoff is 22 December 2026.

## 1. Read in this order

1. This file.
2. [DESIGN.md](DESIGN.md): a copy of the accepted design, version 99. The [live doc](https://claude.ai/artifact/SMCgHg2zycQea6qs8g1c8w) is the source, if you can open it. Do not change it.
3. [RULESET.md](RULESET.md): all rules in one place, the weak points and the gaps.
4. [rules_test.py](rules_test.py): a throwaway test of the rules. It needs only Python and no packages. Do not build the framework on top of it.

## 2. Your task

1. Write a plan for **stage 1** only: the turn, the rules, the record and the dashboard, with scripted players and no AI.
2. Do not write code before the two artists accept the plan.
3. Do not run any experiment with an LLM in stage 1.
4. Shape the parts so that stage 2 (Sonnet against Haiku) needs no rewrite.
5. Bring your own design ideas. The artists chose a second agent to get more variety. Section 4 shows what is fixed and what is free.

## 3. What the project is

It is an artwork, not a research project. Two artists make it, and they use a scientific method: small versions, one change at a time, and a record of every run. Four LLM agents act as Europe, Asia, Africa and America from 1997, for 30 simulated years. The question is broad: what is this AI behaviour like, and how is it like or unlike people, science-fiction AI and traditional programs?

Two consequences for the plan:

1. Do not aim for an outcome. New institutions or new words are welcome, but no part of the system may push for them.
2. The record is the material of the artwork. Keep every prompt, answer, decision and dice draw in full.

## 4. What is fixed and what is free

### Fixed: the artists decided these

1. Four players, and four is the maximum for the MVP. Rest of World is one silent row.
2. Three actions per turn. One turn is one year. A run is a batch, not live.
3. The setup is plain: a short frame, a history summary, five fixed goals per player and no press agent.
4. The referee is Opus. The players use one light model per experiment.
5. An LLM proposes and code decides the numbers. The exception is a nuclear attack.
6. A player states the size of a nuclear weapon, and the referee decides the outcome. A list of fixed effects was refused.
7. The comparison line is the trend from 1987 to 1997, not the real history after 1997.
8. Dramatic climate change and world conflict must be possible, without a push to the players.
9. Food supply per person is a metric. It connects to displaced people and to trade.
10. The history folders are made automatically in the dispatch step after turn 1.
11. The dashboard shows the goals clearly, tracks context size and run time, and has a very simple map with the metrics and the land. It has no pins.
12. The artists keep their hands off during a run.
13. The run must not hit the five-hour usage limit.
14. The 20 goals, the start values for conflict and the trend for Europe without Russia are accepted.

### Free: I proposed these, and you can propose something better

1. All sizes, costs, limits and chances in RULESET.md.
2. The order inside a year, and everything marked "test only".
3. The format of the record, the registers and the run file.
4. The language, the libraries, the storage and the form of the dashboard. **The artists have not chosen a stack.** Ask them.
5. How the lookup finds history entries. The doc says subject words, which is simple. Another method is possible.
6. The map with 100 tiles per player.
7. The design of the scripted players.

If you want to change a fixed point, ask first. If you change a free point, say what you change and why.

## 5. The computer and the tools

1. A MacBook with an M3 Pro and 18 GB of memory.
2. Python 3.13.18, uv 0.13.6, Node 26.13.0, `claude` 2.1.312, `codex` 0.179.0.
3. This project folder is not a git repository yet, and it has no code apart from this folder.
4. The agents run through command-line tools on two personal subscriptions (Claude Pro and ChatGPT Pro). There is no API key and no API budget.
5. A public version with visitors who start model calls needs an API key and a budget. That is stage 8.

## 6. Model calls, for stage 2

You do not need these in stage 1. They decide the shape of the part that calls a model.

### Claude

```
claude -p --model <full model name> --system-prompt "<text>" --tools "" --setting-sources project,local --strict-mcp-config --disable-slash-commands --no-session-persistence --output-format json
```

1. This lowered the context from 51,315 to 834 tokens. The rest cannot be removed on a subscription login: the real date, the model name, the working folder, the operating system and the account email. Run it from an empty folder with a neutral name, so that no project file enters the context.
2. Use full names: `claude-opus-5-6`, `claude-sonnet-5-6`, `claude-haiku-5-5`. On 22 December 2026, the short names `opus` and `sonnet` gave version 5.5.
3. Use `--output-format stream-json --verbose` to see the usage limit. The stream has a `rate_limit_event` with `unifiedWindows.five_hour.utilization`, `unifiedWindows.seven_day.utilization`, `resetsAt`, `overageStatus` and `isUsingOverage`.
4. Pause when the five-hour value reaches 0.70. Stop if `isUsingOverage` is true, because this account allows paid use above the limit.

### Codex

```
CODEX_HOME=~/.codex-aiun codex exec --ignore-user-config --ignore-rules --ephemeral --skip-git-repo-check --no-subagents -s read-only --json -m <model>
```

1. Light models: `gpt-6.2-sol` and `gpt-6-luna`. The folder `~/.codex-aiun` exists and has a login. Do not read or copy its login file.
2. Add `--disable <feature>` for each feature that `codex features list` shows as true.
3. Add these with `-c`: `model_instructions_file="<file>"`, `web_search="disabled"`, `project_doc_max_bytes=0`, `skills.include_instructions=false`, `skills.bundled.enabled=false`. Also set `include_environment_context`, `include_permissions_instructions`, `include_apps_instructions` and `include_collaboration_mode_instructions` to `false`.
4. Without `web_search="disabled"`, the agents can read the real future on the web.
5. Add `-c model_catalog_json="<file>"`. The file is a copy of the two model entries from `~/.codex/models_cache.json`, with `shell_type="disabled"`, `apply_patch_tool_type=null`, `experimental_supported_tools=[]`, `supports_search_tool=false`, `tool_mode=null` and `multi_agent_version=null`.
6. The clean context is 352 tokens, with no date and no web.

## 7. Size of a run

| Per run of 30 years | Calls |
|---|---|
| Messages (4 players × 2 rounds) | 240 |
| Action sets | 120 |
| Diary entries | 120 |
| Objections (4 per chronicle) | 24 |
| Referee, one per year | 30 |
| Chronicles, one per 5 years | 6 |
| History folders, first run only | 4 |
| **Total** | **544** |

**The cost table in the design doc is probably too low.** It gives about $4 for the referee and $13 for Sonnet players, at API list prices. I found two reasons after I wrote it:

1. In my one small Sonnet test, all new input was written to the cache at twice the normal input price. If no call reads from the cache, the same run costs about $6 and $23.
2. In that test, 331 of the 389 output tokens were thinking tokens. My estimate of 600 output tokens per player call does not include them separately.

These are not bills, because the runs use a subscription. They show that the share of the five-hour limit is unknown. Measure a run of 3 years before any full run. Put the text that does not change at the start of each prompt, so that calls can read from the cache.

Players in one step do not need each other, so their calls can run at the same time. One message round is then as slow as its slowest call.

## 8. Decisions that the plan must make early

1. **Same dice.** Two compared runs must get the same chance events. Give each draw its own seed (RULESET.md, part 11, item 12).
2. **One interface for a player.** A scripted player, a Claude player and a Codex player take the same dispatch and give the same answer format.
3. **An append-only record.** The ledger, the registers and the dashboard are all calculated from it. A finished run never changes.
4. **Save after each year.** A pause for the usage limit must lose nothing.
5. **Who sees what.** Keep public, private, referee-only and artist-only text apart in the data, not only in the prompts. Private messages, private lines and diaries must never enter the wrong context. Test this automatically.
6. **The gaps in RULESET.md, part 11.** Decide the simple ones. Ask the artists about the ones that change the meaning of the work: what happens when a player receives or refuses displaced people, and what a nuclear attack does to the years after it.

## 9. Tests that stage 1 needs

1. With no action and no shock, 2027 matches the table in RULESET.md, part 4.
2. Two runs with the same seed and the same scripted actions are equal.
3. When one scripted action changes, all chance draws stay the same. The results can differ.
4. No private text reaches a player that must not see it.
5. Scripted players that use single actions show if words cause too many wars (RULESET.md, part 10, item 1). **This is the biggest known problem in the rules.** One public condemnation per year between two players gives a war in 92% of runs. Propose a change, and ask the artists.
6. A run that stops after a year and continues gives the same result as a run without a stop.

## 10. What nobody has checked

1. No LLM has played one turn. The frame, the goals and the history folders are drafts on paper.
2. The rules test covers only a part of the rules. RULESET.md, part 9, lists what it leaves out.
3. The climate range (1.0 to 2.3 °C per 1,000 Gt of carbon) comes from a Wikipedia page about the IPCC report. The IPCC site refused the request.
4. Parts of the nuclear and disaster facts come from Wikipedia summaries. Check them before they enter a prompt.
5. The study with the 52% gap between pretended and real ignorance was read only in part.
6. The World Values Survey numbers are counts without population weights, from a small set of countries.

## 11. How to work with the artists

1. Write in short, plain sentences, without jargon or idioms. Number the items in a list, so that they can answer by number.
2. Never undo an edit that they made. If you think an edit is wrong, ask.
3. Keep documents short. Remove long justifications.
4. Say clearly what you did not test.
5. The code must be original. Civilization V and other games gave ideas for rules, but no names, art or text.
