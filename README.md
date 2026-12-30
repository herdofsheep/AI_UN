The AI UN project.

Four AI players act as the governments of the USA, China, Europe and Russia from 1997. Rest of World adds CO2 and has no agent. An AI referee decides what happens with each order. Code computes the numbers and what the people and the rich think of each government, and it saves every word. This is an artwork made with a scientific method.

## Read these files first

The two artists [Megan Bates](https://meganbat.es/) and [Rebecca Aston](https://rebeccaaston.com/) decided what these files say.

1. [The first ideas](docs/human_docs/initial_ideation) and [the first prompt](docs/human_docs/initial_prompt) show where the project started, in the artists' own words.
2. [The design](docs/DESIGN.md) gives the purpose, the players, one year and the verbs. [The four governments](docs/FOUR.md) gives the new borders, sources, gaps and choice of goals.
3. [The rules](docs/RULES.md) give each rule of the third version with its numbers, its reasons and our decisions.
4. [The assumptions](docs/ASSUMPTIONS.md) list what our world takes to be true, and which of it has a source.
5. [The implementation plan](docs/IMPLEMENTATION_PLAN/README.md) gives the checks before the first model run and the order of the experiments. [The first results](docs/IMPLEMENTATION_PLAN/RESULTS.md) and [the second results](docs/IMPLEMENTATION_PLAN/RESULTS_2.md) compare the runs with models.

The program does not read these files. If you change a number in the rules, change it in `experiments/continents.toml` for the shared rules or `data/four.toml` for the new start values.

## Before you start

1. Install [uv](https://docs.astral.sh/uv/). The first `uv run` command installs Python and the packages.
2. For a run with models, install the `claude` tool and sign in. The sample runs, the dashboard and the tests do not use it.

## Sample runs

A sample run uses replies that we wrote. It makes no model call and takes about one second.

```bash
uv run aiun run experiments/sample/four.toml
```

In `four.toml`, each player chooses four goals from its diary and one from the survey. Russia writes to the USA about START. China invests in efficiency.

The other samples keep the earlier players. In `a.toml`, `b.toml` and `c.toml`, Africa promises Europe that relief ships can pass. In A, Europe does not know that the port refuses its escort. In B, Europe knows and leaves the escort behind. In C, Europe knows and sends the escort.

## Dashboard

```bash
uv run streamlit run dashboard/app.py
```

1. In a browser, open the address that the command shows. It is http://localhost:8501 if that port is free.
2. Choose a run on the left. To compare two runs, choose a second run with the same players.
3. Choose a view. The view **The people and the rich** shows what each government did beside what its people went through. The view **Several runs** compares up to five runs with the same number of years. Its switch **Hide the models** is for a blind test. The search field in **Registers and words** opens each text that names a number such as #43.

The dashboard never changes a run. During a run, it shows the years that are complete. Reload the page to see more.

To choose a light or a dark page, open the menu ⋮ at the top right. "System" follows the setting of your computer. The browser keeps your choice.

## Runs with models

**Warning.** Calls that are already in progress can still cost money after a report of paid use. Read [the checks before the first call](docs/IMPLEMENTATION_PLAN/README.md#before-the-first-call) first.

A run with models uses the limits of your Claude subscription. A player with a GPT model uses your ChatGPT subscription. The next test, `experiments/test.toml`, makes 112 calls in 6 years. A run of 30 years makes about 550. Each correction and each fall of a government adds a call.

The players of this test search a library of Wikipedia pages on your computer. Build it one time, before the first run:

```bash
uv run aiun library library/pages.toml
```

This command uses no model. It downloads 5,744 pages in about an hour, because Wikipedia limits the requests. Then start the run:

```bash
uv run aiun run experiments/test.toml
```

The command shows the folder of the run. Six things can pause or stop a run:

1. **A usage limit.** The program checks every report against 70% of the five-hour limit and 90% of the weekly limit. If it reaches either limit, it waits for the reset. It stops if the reset is more than 6 hours away.
2. **Paid extra use.** After any report of paid use, the program makes no more calls until the reset. A restart does not change this.
3. **A failed call.** The run tries again after 1 minute and after 10 minutes. Then it stops.
4. **Three bad replies of the referee.** The run stops. After three bad replies of a player, the run continues, and that player does nothing in that step.
5. **No usage report.** The run stops if a Claude call gives no current report for both limits. Check your usage by hand, then resume.
6. **Your own stop.** Press Ctrl-C.

To continue after a stop, use the folder of the run. The run uses the saved replies again and asks only for the missing ones.

```bash
uv run aiun resume runs/<folder>
```

To check a complete run, replay it. A replay makes no model call and changes nothing. It stops with a message at the first row that is not the same. This can occur after a change of the code. The file `setup.json` in the run folder has the version of the code. A run of an earlier version resumes and replays with the copy of the code in its own folder.

```bash
uv run aiun replay runs/<folder>
```

## New experiments

`experiments/first.toml` sets the players, history and goal weights. It takes the shared rules and limits from `continents.toml`. For a new experiment, make a new file beside it. Name the base and give only the rows that change:

```toml
base = "first.toml"
name = "haiku"
years = 30

[models]
player = "claude-haiku-5-5"
```

A player can have a model that starts with `claude-` or `gpt-`. The referee can too. To give each player its own model, name each player:

```toml
[models.player]
Europe = "claude-sonnet-5-6"
China = "gpt-6-luna"
Russia = "claude-haiku-5-5"
USA = "gpt-6.2-sol"
```

These run files exist:

1. `test.toml` is the next test: 6 years with one model as all four players.
2. `continents.toml` keeps the original four continents. In `exchange.toml`, Europe and Africa exchange their numbers. It shows if history or position decides the orders.
3. The folder `models/` has the first comparison of models: a pilot, five run files and their history files. A run with today's rules does not use these history files.

Three rows change what the players know:

1. `rules_text = "told"` gives the players the text that says what each order does. With `"discover"` they learn it from what happens.
2. `history` names the folder of the past. The folder [history_four](history_four) has each diary, the positions of 1997, the goals and 38 cases from the past. You can correct the files between two runs. A line with a wrong name, field or year stops the program before the first call.
3. `library` names the file with the Wikipedia pages. If this row is empty, the players search the cases of their history folder.

Each run keeps a copy of its settings, prompts and history. A later change of a file does not change an earlier run.

## Contents

| Place | What it has |
| --- | --- |
| `aiun/` | One run from the first year to the last. Start with `run.py` |
| `aiun/rules/` | The rules of the world. The first line of a file names its rules in `RULES.md` |
| `prompts/` | Every fixed text that a player or the referee reads |
| `history_four/` | The diaries, positions, goals and cases for the four governments |
| `data/` | The start values and the script that checks them against the sources |
| `history/` | The earlier history for the four continents |
| `library/` | The list of the Wikipedia pages. `aiun library` downloads them and builds `library.db` |
| `experiments/` | The run files |
| `dashboard/` | `app.py` shows the page. `queries.py` asks one record, and `comparison.py` compares several. They do not use Streamlit |
| `tests/` | The tests |
| `AGENTS.md` | Technical instructions for an agent that runs the models or changes the code that calls them |
| `docs/` | The documents of the artists. `docs/MVP/` has the design and the rules of the first version. See [Read these files first](#read-these-files-first) |
| `runs/` | One folder for each run |

The file `record.db` in a run folder is the full record in SQLite: each prompt, reply, event, change of a number and draw of chance.

Warning: Git does not save `runs/`. Make a copy of each run that you want to keep.

## Tests

The tests make no model call. The [code review](docs/CODE_REVIEW.md) gives the results of the sample experiments and the questions for the artists.

```bash
uv run pytest
```

```bash
uv run ruff check
```
