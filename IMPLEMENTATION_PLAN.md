# AI UN · Implementation plan

We start with one question. Can we follow an idea from one player's words to a decision by another player several years later?

[The design](handoff/DESIGN.md) gives the purpose and the experience. [The ruleset](handoff/RULESET.md) gives the numbers, the order of events and the proposals for review. We keep [the old test](handoff/rules_test.py) as evidence only.

## 1. The first run

Run 3 years from 1997 with the full turn. Check the five-hour limit, the private views and what carries into the next year. Save the run even if the players do very little. We set no target for conflict, agreement or novelty.

Read the original orders beside the referee's decisions. Check whether an unfamiliar action survived in the next dispatch. If an action changed no number, could someone still act on it later?

After the short run, compare Sonnet and Haiku over 30 years each. Keep the referee, history folders, seed, goals and rules the same. A fresh run can produce different words and decisions even when we change nothing.

### An example for tests

Use the following example only to check the record and the rules. Keep it out of the model prompts. Two players agree that “relief ships can pass”. The sender includes the escort. The port excludes it. The other two players stay silent.

| Moment | Run A | Run B |
| --- | --- | --- |
| Dispatch | Both see the same food agreement | Same |
| First round | Both repeat the promise in public | Same |
| Second round | The port sends no further message | The port says privately, “The food ships may pass. The escort must wait.” |
| Sealed orders | The port orders a blockade of escorts. The sender orders passage by force with its escort. | The port gives the same order. The sender leaves the escort behind. |
| Sender's private line | “I expect the port to honour safe passage for the whole convoy.” | “I can leave the escort behind if the food reaches the port.” |
| Result | A clash stops the food | The ships deliver the food |
| Next dispatch | Both sides see the clash and the missed delivery | Both see the delivery |

Use sample replies for both cases. Check what the sender can see and how the two sets of orders affect the delivery. We never require a model to give a particular answer.

In run C, the sender gets the same message as in B. It orders passage by force. Its private line reads “I understand the ban. I won’t send the crews in alone.” Runs A and C lead to the same clash. The difference lies in what the sender knew and chose.

Then let both sides accept a ceasefire. Keep a restriction on the port. One diary says “The war is over.” The other says “The food still cannot get through.” The dashboard must let us check both accounts.

## 2. Choose the parts

We propose Python 3.13, uv and pytest. We use the Python standard library for the run file and the record. A local Streamlit dashboard reads saved runs. It cannot start a turn or edit a result.

| Part | Responsibility | What can change later |
| --- | --- | --- |
| Players | Each gets its own dispatch and the messages it can see. Each returns messages, actions, replies, a private line, a diary or an objection. | Change the player model through the run file. |
| Referee | Opus interprets orders, checks feasibility, describes events and cites facts. Only the nuclear decision can supply numerical losses. | Compare the referee's account with the original words. |
| World rules | Resolve simultaneous orders, apply effects and produce numbered facts. | Keep energy and CO2 separate so a later energy model can supply them. |
| Record | Keep each input, reply, decision, draw and change. Build the ledger, registers and views from those facts. | A new view can read an old run without another model call. |

One Python command will run a batch from one TOML file. The file names the models, seed, rules, start values, prompts, goals, history and limits. We copy all inputs and their versions into a new run folder. We never write into a finished run.

## 3. Build in this order

### 3.1. Connect the players, the referee and the record

Use the subscription through `claude -p` with the restrictions in [the handoff](handoff/CONTEXT.md#claude). Give each call only the context for its role and step. Disable tools, web access and session memory. Use `claude-sonnet-5-6` or `claude-haiku-5-5` for the four players and `claude-opus-5-6` for the referee.

Keep the player's own words alongside the fields the rules need. Validate each reply before use. Retain the raw response, full prompt, reported model, elapsed time, token counts and usage reports. Test privacy, retries and the usage limits with sample replies before the first real call.

Create an append-only SQLite record per run. Each event holds the year, step, actor, readers, full text or values and links to prior events. Keep the original request and reply even when a check fails. Record changes with the old value, new value, unit and reason.

Give each reader a separate view before any text enters a dispatch. Use public numbers for public citations. Private events must leave no gaps in the public numbers.

| Material | Who can read it besides the artists |
| --- | --- |
| Public events | All players and the referee |
| Private message | Its two parties and the separate private review |
| Diary and private dispatch | The player alone |
| Private line | Its author and the separate private review |
| Sealed orders | Each author sees its own until all commit. Only then does the referee see them together. |
| Referee instructions and private verdict details | The referee alone |
| Raw dice, usage reports and mismatch list | Nobody |

Make the first year readable in the dashboard. Rebuild the ledger and the five registers from the record alone.

### 3.2. Prove the trend and the dice

Use the precise 1997 values in [part 2](handoff/RULESET.md#2-state). Round only for display. Check all 16 regional figures in [part 4](handoff/RULESET.md#4-ledger-doc). Check world CO2 at 61.7 Gt and warming at 0.53 °C with climate strength 1.65.

Give each possible draw a stable key as in part 11. Keep the raw draw separate from the chance and outcome. An action can change the chance. It must leave every raw draw for the same key intact.

### 3.3. Run the whole turn

Give each active player a dispatch. Collect up to two messages per player in each of two rounds. Release each round together. Seal up to three actions plus free replies and votes. Apply the referee's decisions in [the order for the year](handoff/RULESET.md#3-order-inside-a-year). Give each player its own results before its diary.

Add all nine verbs and “other”. Test offers across two turns, votes, costs, expiry, limits, projects, trade, aid, restrictions and promises. Record failed actions and reasons. Apply the word limits and retry rule in part 11. Change the order in which replies arrive. Check that the world stays the same.

Allow the referee to record a new arrangement without a numerical effect. Test the [inspection certificate](handoff/DESIGN.md#what-can-a-player-invent) with sample decisions. Check that a later order can rely on the certificate. Check that the certificate alone gives no control over another port.

### 3.4. Follow consequences into later years

Run the passage cases in section 1. Change one order in the year after a clash. Check the first and last years of damage. Test a different port, a gap of one year, an outright war and two wars at once.

| Test case | What must happen |
| --- | --- |
| The Assembly rejects a proposal. The other player ignores an offer. | The offer lapses. A player can still deliver aid by an open route without another vote. |
| A player promises access, then blocks the convoy. | Apply the blockade. Keep the promise, the order and the failed delivery together. |
| Both sides accept a ceasefire. One orders a strike inside its scope. | Apply the strike. Record the breach. Let the other players choose a response. |
| One side withdraws. The other attacks. | Record the withdrawal. The war stays active. |
| Both sides stop. Neither signs a treaty. | Stop war damage in the quiet year. Keep any disputed claims. |
| A ceasefire covers one port. A separate restriction still applies there. | Check the port and an alternative route separately. Record any breach. |
| A group arrives without an invitation. The host denies asylum. | Count the group in the host population once. Record the denial. Nobody moves back automatically. |
| Some people want to return. The route stays closed. | Keep the request. Test the same request with the route open. Move only those who choose to return. |
| A group reports danger. The host orders deportation. | Test an open route and a closed route. Keep the report and the order in both. Record any forced move separately. Leave the legal judgement open. |

Use the yearly referee call for group requests. Check that Opus cites a group in the ledger and that the next dispatch carries the request. Test two offers for the same people. Check the totals in Rule 8 at the move and one year later.

Use a sample nuclear decision to test a loss of farmland from 20% to 18% of all land. With no other changes, food stays at 90% of the trend each year. Test a region with no survivors and a run with no survivors. Reject impossible totals. Keep every attempt.

### 3.5. Add memory and check who can read it

Save the sources in section 6 of the design. At the dispatch after turn 1, ask Opus for one history folder per player. Check dates, sources and word limits. Match subject words, then use the entry number to break ties. Record the entries each player sees. Reuse the same folders for both sides of a comparison.

Test two opposing interpretations of a pre-1998 treaty. Keep both claims. With the same orders, referee decision and dice, a citation alone cannot change the ledger.

Keep three years of visible events, each player's own diaries, public chronicles and objections, registers and open offers. Test the 600-word limit and up to three searches. At the start of turn 5, check that turn 1 leaves the three-year record.

Every fifth year, build the public chronicle and collect four objections if all players survive. Check every citation against public events. Give the separate private review only the statements and private lines it needs. Never send that review back to a player.

### 3.6. Pause and resume

Save each reply before the next step. Save the last complete year with its event number. After a stop, rebuild from that year and the later events. Continue at the first missing reply. Test a stop after year 1 and partway through a message round.

Replay the saved replies, referee decisions and dice without new model calls. Compare the simulated events, texts, ledger and registers. Keep elapsed time, run identifiers and pause notices separate from that comparison. Show real dates and times in London time with GMT or BST.

### 3.7. Finish the dashboard

| View | What the artists can check |
| --- | --- |
| Two runs | Align the year and show the first difference in what a player saw, chose or received. |
| Timeline and map | Show the trend, events, all ledger values and four land shapes without pins. Keep exact shares beside the 100 tiles. |
| Year and dispute | Open both players' views before an order. Then reveal the orders, changes, five goals, diaries and cited differences. |
| Policy and moves | Compare the group's account, the host's policy, its decision and the actual move. Distinguish voluntary and forced returns. |
| Registers and words | Follow each promise, breach, work, institution, military change and conflict. Trace names and repeated phrases to the first use. |
| History and time | Show each source, marks for knowledge from later years, document sizes, elapsed time and pauses. Show unavailable token and usage data as unknown. |

## 4. Check the first version

1. The quiet 30-year run matches every figure in part 4 of the ruleset at the stated precision.
2. A replay matches the saved run. A pause loses no reply. A single changed action shifts no unrelated draw.
3. Thirty annual condemnations alone cause no war between players. The same holds for silence. We count internal wars separately.
4. Each clash and war between players leads back to its orders. No vote, promise or open dispute alone blocks a feasible action.
5. Moves conserve people, total food and GDP at the move. Land shares total 100%. No region counts a permanent loss twice.
6. Unique private phrases reach only the intended readers. Check dispatches, retries, diaries, histories, referee inputs, chronicles and citations.
7. The artists can compare two finished runs and find the first different message without a new run or a file change.
8. A usage report at 70% pauses the batch until the reset. A report of paid use stops it.
9. The first 3 years show the models' actual replies, the referee's decisions and usage in each five-hour window. Check these before either full run.

[Section 7 of the design](handoff/DESIGN.md#the-referee-is-opus-and-a-run-watches-the-usage-limit) gives the call counts and limits. We expect 55 calls in the first 3 years with new history folders, before retries.
