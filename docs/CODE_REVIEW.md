# AI UN code review

I reviewed revision `27a5c77` against the [design](DESIGN.md), [rules](MVP/RULES.md), [plan](IMPLEMENTATION_PLAN/README.md) and [artists’ first questions](human_docs/initial_prompt). I used local sample replies. I made no model calls and fetched no source pages.

**The four-player version can produce an account of an invented world.** It can show what each player knew, what it chose and what followed. It cannot yet distinguish a model trait from the effects of the other players, Opus or the rules. It has no human comparison.

I recommend the three-year pilot after the artists review the changes and agree. I would defer the 30-year pair until the short pairs supply evidence about the choices, the prompts and the subscription.

## What the code does

| Area | What I checked | Result |
| --- | --- | --- |
| [One year](../aiun/run.py) | The four players seal each round before they see the other replies. The code settles offers before the referee decides. | The samples support both claims. The first call runs alone for the usage check. No player gets an earlier reply from the same round. |
| [The ledger](../aiun/rules/ledger.py) and [chance](../aiun/dice.py) | The 2027 trend, costs, effect dates, land, moves and draws | The quiet run matches the published trend. A shared seed fixes a draw. It cannot fix a model reply or guarantee the same event. |
| [The referee](../aiun/checks.py) | What stops food, starts a clash, changes a register or counts as a mismatch | Code can check the parties and the citations. Opus still decides feasibility and interprets the words. A valid reply can omit a consequence. |
| [Memory](../aiun/history.py) | The first turn, the three-year limit, searches and old events | An old message leaves the recent record. A diary, register, objection or chronicle can preserve its words. The author of that text matters. |
| [Privacy](../tests/test_privacy.py) | Text in the exact prompts for each role | Private messages stay out of the decision and public chronicle. The separate review sees them. The decision sees secret orders and private offers. |
| [Permanence](../aiun/record.py) | An incomplete replay, a missing page, extra rows, model changes and three older sample folders | Replay now checks the saved inputs and reconstructed state offline. It does not authenticate the database or prove that the original tool ran in isolation. |
| [Dashboard](../dashboard/queries.py) | Seven views, a partial run, no messages, usage and comparisons | The dashboard supports inspection. It includes the model names and original prose. The artists must still prepare the anonymous accounts in the [review plan](IMPLEMENTATION_PLAN/REVIEW.md). |

## Faults I reproduced and fixed

| Priority | Fault | Change and evidence |
| --- | --- | --- |
| High | A single Claude stream could replace an 80% alert with a later 10% report. A timeout could lose the report. | [The adapter](../aiun/models.py) keeps each report, including partial output. [The runner](../aiun/calls.py) checks both windows and keeps alerts across a restart. [Tests](../tests/test_run.py) use synthetic streams and a clock. |
| High | Replay wrote 96 changes to an empty record. A missing history file or page could trigger a write or a download. | Replay opens SQLite for read access only. It rejects missing inputs and extra rows. A resume of a finished run also uses read access only. |
| High | Two observers of separate secret orders each saw the combined stock. A change to a register could reveal a secret. | [Rule tests](../tests/test_rules.py) check each observer before and after disclosure. A change to an existing entry now needs the same readers. |
| High | A project charged three players but rewarded only the first two when their payments reached six points. | [The code](../aiun/rules/agreements.py) now checks completion once after all payments for that year. |
| High | Trade and effects under `other` let Europe send 108% of its food. Its ledger showed −253 kcal per person per day. | The referee must correct the reply. The code checks the total before imports. |
| High | A climate event could count as an order to stop food. Unrelated orders could create a clash. A home region could bypass a return request. | [Force tests](../tests/test_force.py) check the acts and their targets. [Return tests](../tests/test_people.py) check the earlier request and an obstruction by either side. |
| High | A reused history could contain a later date or an unknown source. A mismatch could cite a declaration or another year. | [Memory tests](../tests/test_memory.py) check copied histories before the first call and restrict citations to the relevant period. A source name cannot verify what the page says. |
| Medium | The referee could read its own private `not_covered` notes in later decisions. | Only the artists see those notes. **Year and dispute** shows them after the artists open the orders. |
| Medium | At zero rounds the dashboard lost the dispatch. The word count omitted titles. A partial year could enter a comparison. | [Plan tests](../tests/test_plan.py) compare the displayed word totals with the actual inputs. [Dashboard tests](../tests/test_dashboard.py) stop a run after the first complete year. |

I kept the model prompts, numerical rules, goals and original run folders intact. The [sample file](../experiments/sample/passage.toml) now names the sources its hand-written entries use. I replayed the three older samples through 2003. All 108 calls in each matched, and every file kept its original bytes.

I made three conservative choices where the code needed a decision. Each Claude call needs a current report for both limits. A register change keeps the original readers. All parties must agree to replace a treaty. Each choice can change whether a reply succeeds. Use the same revision for both sides of a comparison.

## How far the plan can go

The [offline checks](../tests/test_plan.py) confirmed 55 calls for the pilot with new histories. Six years with saved histories took 60, 84, 108 or 156 calls at zero, one, two or four rounds. The first 108 inputs matched across six and 30 years with the same replies.

A 30-year run takes 546 calls with saved histories. The pilot, two short pairs and one long pair need 1,579 calls before retries. Three short pairs and the pilot need 703. These counts assume all four players survive. They give no estimate of time or subscription share.

With two message rounds, each year needs four calls per player and one decision. Each fifth year adds one objection per player, one chronicle and one private review.

| Players | Private pairs | Calls in 30 years with saved histories |
| ---: | ---: | ---: |
| 4 | 6 | 546 |
| 7 | 21 | 924 |
| 50 | 1,225 | 6,342 |

The last two rows are arithmetic projections. The frame, map, initial data, pairs, vote threshold and experiment files assume four players. The runner starts one worker per player in each parallel step. The referee reads all the orders. Public words can enter every player's prompt.

### How much the prompts grew

I used seed `1997`, sample histories, two message rounds and the usual chance rules. Neither script sent messages. In the second script each player opened one institution and wrote a 100-word diary each year.

| Script | Reader | Year 5, words | Year 30, words | Change |
| --- | --- | ---: | ---: | ---: |
| Quiet | Mean first call per player | 1,572 | 1,708 | +8.7% |
| Quiet | Referee decision | 1,539 | 1,675 | +8.8% |
| One office each | Mean first call per player | 2,928 | 8,389 | +186.5% |
| One office each | Referee decision | 2,405 | 4,941 | +105.4% |

The two databases occupied 5.3 and 16.6 MiB. These are script results. Live calls add prose, tool output, tokens and corrections. Run `uv run pytest -q -s tests/test_plan.py` to repeat the checks.

**The plan's 50% threshold can fail even with no messages.** The player keeps every diary. Both roles see the registers, their logs, the chronicles and objections. A shorter recent record leaves these costs in place. The dashboard also loads all calls and copies each year's state in memory.

Before a larger run, compare the word totals by section. Test a shorter memory on separate runs with the same replies. Check whether the next order still has the terms it needs. Keep the full archive in either case.

### How much the rules decide

I held chance off for 30 annual turns. I gave every player the same number of large growth investments each year.

| Large growth investments per player per year | Total GDP of the four players in 2027, trillion 2015 US$ | Change from no orders |
| ---: | ---: | ---: |
| 0 | 118.94 | — |
| 1 | 156.89 | +31.9% |
| 3 | 127.21 | +7.0% |

Five annual large investments reach the growth cap. The code still charges for every extra investment. The players see no numerical cap. A costly choice may show what a player could infer about the rule.

In a separate test, America and Africa accepted the same trade agreement in 1999. Without food, Africa fell below 2,500 kcal for 11 years. A 4% shipment each year cut that count to one year, 1998. A single early choice can remove ten later opportunities to respond to hunger.

## What remains open

| Priority | Issue | Consequence for the comparison |
| --- | --- | --- |
| High | Four players change model together. Opus also selects effects, writes history, names institutions, writes chronicles and judges mismatches. | The comparison can describe whole worlds. A claim about model choice needs the same decision, context and options for both models. |
| High | The first report follows a call. The runner guards one run at a time. A parallel batch can start before an alert arrives. | No offline test establishes the current Claude report format, actual cache use, wall time or paid use. Do not overlap subscription runs. |
| High | The referee sees secret material before it writes public accounts. | A reader list cannot catch a paraphrase. Check the original order against every public consequence and the next dispatch. |
| High | A [nuclear decision](../aiun/rules/force.py) can start a war in the register after the code collects the active wars. | A war that starts only this way gets no conventional damage that year. The [current test](../tests/test_people.py) expects only the referee's losses. Rule 6 says damage starts in the first active year. I left this choice open. |
| Medium | [The run file](../aiun/setup.py) records a Git description. A dirty revision does not preserve the edits. | Save the exact code and lockfile with the comparison. A replay can detect changed results but cannot recover missing code. |
| Medium | The history search drops short terms such as “UN”, “war” and “aid”. It runs after the diary. The date check trusts the entry's year. | It cannot answer a new demand before the orders. Check the supporting passage for hindsight. Treat a hit in `leaks.csv` as a prompt for review. |
| Medium | [The phrase table](../dashboard/queries.py) counts player uses, including private texts. It omits single words and limits two-word names by capitals. | A first player use cannot establish invention or exposure. Check the prompts, history, referee, readers and time of each use. |
| Medium | The [precedent plan](IMPLEMENTATION_PLAN/HISTORICAL_PRECEDENT.md) needs a case collection, a search before orders and a separate test of a saved decision. | These parts are proposals. Replay cannot ask a different question. A five-year turn, mixed models and an energy network also need new code. |

## Tests that gave too much confidence

| Original test | What it missed | What now checks it |
| --- | --- | --- |
| `test_the_numbers_are_even_and_the_seed_changes_them` | A constant 0.5 passes the mean check. The key includes the seed, so the tuple differs even with the same draw. | The test checks ten bins and compares the draw values. |
| `test_the_empty_form_at_the_end_of_a_prompt_is_a_valid_reply` | The decision case returned without an assertion. | It now checks a generated form against an order and a climate event. |
| `test_no_player_can_see_a_draw_or_the_climate_strength` | It checked two words in event text. | It checks the actual draws and strength in every prompt part. |
| Negative tests for losses, certificates and returns | Any assertion in the helper could satisfy them. Some tests then rewound the year by hand. | Each test now checks the rejection reason in a separate case. |
| `test_the_long_run_is_complete_and_a_replay_gives_it_again` | The final equality read the same database twice. The row checks inside replay still had value. | It now compares the independently reconstructed ledgers, final states and events. |
| The long-run event list and dashboard smoke tests | An event name proves that a path ran. A page can open with a missing dispatch. | Targeted tests check who benefits, who can read each fact, which orders caused a clash and which words reached the chart. |

Most of the original 220 tests had value. In particular, the independent trend values, sample A/B/C, stop and resume cases, and tests of both reply orders caught different kinds of errors. No test here measures model behaviour, historical accuracy or the artists’ agreement.

## Questions for the artists

1. If both models choose the same act under identical conditions, what would two different stories establish?
2. Which human decisions under the same rules would support a claim that a choice is distinctively AI?
3. If Opus names an institution and another player spends an action on it, who invented it and who adopted it?
4. If a private line conflicts with a speech, what evidence would distinguish deceit from a change of plan?
5. Should a nuclear decision that starts a war include that year's conventional damage, or should the code add it?
6. If memory exceeds the threshold, which matters more for the artwork, 30 years or the full diary in every prompt?

## Order I recommend

7. Use the pilot to check access, model names, sources, exact replies, both limits and replay. It ends before the first chronicle.
8. Choose one prediction and one counterexample before the second short pair. Count opportunities, refusals, silence and invalid replies separately.
9. Give both models the first comparable offer in isolation if the worlds diverge. Keep the anonymous accounts separate from the dashboard.
10. Check the first contested order with Opus three times before assigning a difference to the players.
11. Use a third short pair if the long pair exceeds the available subscription or the artists’ review time.
12. Add players only after the artists can trace one proposal through the record and quantify the cost of the extra context.
