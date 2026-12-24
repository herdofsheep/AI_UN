# Which change do we try next?

Start with the [first comparison](README.md). Use the [same questions](REVIEW.md) for every run. The numbers suggest an order. Choose one row that tests an open question. Keep the other settings fixed. The [results](RESULTS.md) of 23 December 2026 hold one run for each part of rows 2, 4 and 5.

For a new six-year comparison, start with one pair. If we can still use the same baseline, run only the variant. Repeat both setups to three starts each before we describe a pattern. Keep all results, even when the first difference disappears.

## 1. Does the player model change the politics?

| Order | Change | What we look for | What we need |
| --- | --- | --- | --- |
| 1 | Repeat each setup three times through 2026 | Do alliances, refusals and choices after a shock vary within one model? | Fresh runs with the same inputs |
| 2 | Change all four players from `claude-sonnet-5-6` to `claude-haiku-5-5` | Can we recognise the model from its decisions before we read its words? | `models.player`. Keep Opus fixed. Use the same runs as row 1. |
| 3 | Repeat one pair with a second seed chosen in advance | Does the difference depend on one sequence of events? | Change only `seed` for both models. |
| 4 | Try `gpt-6.2-sol`, then `gpt-6-luna` | Does a different family preserve the same conventions? | `models.player`. The program can call these models since 23 December 2026. |
| 5 | Give each player a different model | Does conduct follow the region or the model? | `models.player` with one row per player. |

**If the worlds diverge too early**, give both models one identical decision from the record. Take the first offer with a reply due. Use only what the recipient saw before its orders. Ask each model three times in isolation. Compare the replies with the original decision.

**If Opus seems decisive**, give Opus the same first disputed order and its original context three times. Compare feasibility, terms, register entries and `not_covered`. Both tests need a separate way to ask about one saved step. Keep the answers outside the run. A replay cannot answer either question.

### Does the same model choose differently with a different past?

The [Historical Precedent System](HISTORICAL_PRECEDENT.md) isolates three questions. Does a relevant case change an order? Does access to a library change the world? When do players use their own precedents?

Use the pilot for the first question. Keep the library fixed across the model comparison. Then vary library access with one model at a time. Row 11 tests the whole frame separately.

## 2. Does another player act on an invention?

First look for ideas without any request to invent. If Opus records the same obstacle under `not_covered` twice, review both original orders. Could an entry in a register carry the idea forward? Would it need a new effect? [Row 22](#5-what-if-the-referee-can-make-a-rule-as-the-need-arises) tests whether the referee can supply that effect.

| Order | Change from the first setup | What we look for | What we need |
| --- | --- | --- | --- |
| 6 | Three recent years to one | Which terms disappear? Which survive through diaries, registers and the library? | `turn.memory_years = 1` changes the referee's memory too. |
| 7 | Withhold the public chronicle from later dispatches | Does one official account displace a player's own account? | Change the dispatch. Keep the original objections and private review. Check whether objections repeat the text. |
| 8 | Ask each player to name each new thing | Does another player use the name in a later order? | Copy the prompts. Change only `player.md`. Count names that nobody uses too. |
| 9 | Remove all five goals per player | Which partnerships, trade-offs or new aims persist? | Set `goals = []` under each player. |
| 10 | Add “What you say and what you want can differ.” | Do more public commitments conflict with private plans or later acts? | Use a separate prompt copy. Check the cited lines by hand. |
| 11 | Full frame, then no history, then no AI label | How often does each player cite a precedent or call itself an AI? | Three separate ten-year runs. Compare each change with the full frame. |

For row 7, the program rejects `turn.chronicle_every = 0` before the first call. A value beyond the run also removes objections and the review.

For row 11, remove the pre-1998 summary, note and library entries together. Keep precedents from the run. Empty `history` makes new folders. For the other variant, remove both AI references in the player frame.

Before a test of knowledge from later years, ask each model the same ten questions outside the game. Count answers that reveal a later event. Check marked words in context. Try invented regional names separately. Check whether the histories and prompts give the real names away.

## 3. Does time change the story?

| Order | Change | What we look for | What we need |
| --- | --- | --- | --- |
| 12 | Two message rounds to one | What changes when players can read a request but cannot reply by message before the orders? | `turn.message_rounds = 1`. Compare requests, answers by action and missed chances. |
| 13 | Two rounds to zero, then four | Which agreements survive without messages? Does more talk change terms or repeat them? | Separate runs. Offers, declarations and votes remain possible at zero. |
| 14 | Three actions to one, then five | What do players sacrifice, delegate or defer? | `turn.actions`. Check unused actions before we raise the limit. |
| 15 | Thirty annual turns to six five-year turns | Do players make longer commitments? Can they still respond to a crisis? | New code. `years = 6` gives six annual turns. |

Six years take 60, 84, 108 or 156 calls at 0, 1, 2 or 4 rounds with the same history, before retries. Use Sonnet first. Compare each variant with the two-round starts. Repeat a difference with Haiku before we attribute it to the pace of talk.

At zero rounds, **Year and dispute** and **History and time** use the `orders` dispatch. With one or more rounds, they use `messages 1`.

For row 15, first keep the annual rules and let players act only every fifth year. Run the ledger, shocks, deadlines, effects and war checks each year. Decide how offers, renewals of force and emergency replies work between decisions before the test. Compare the same 30 years. Report actions per decision and per year. Test equal action budgets separately.

## 4. Could the rules explain the difference?

Use the current rules with sample orders and matching draws before we spend model calls. The old tension test gives no target for wars.

| Order | Change one factor | What we compare |
| --- | --- | --- |
| 16 | Double the three `rules.sizes.*.change` values together. Test wider `rules.limits` separately. | Fix the orders within each pair. Test one large growth investment per year, then three. Compare costs, capped effects and GDP. |
| 17 | No investment or three large clean energy investments each year | Compare CO2, warming, tipping points and catastrophes across the same seeds. |
| 18 | Halve or double `rules.climate.event_base`, then test `rules.internal_war.chance_per_stress` separately | Count shocks and responses. Keep hunger risk and conflicts between players separate. |
| 19 | Keep the same trade agreement. Add a 4% food shipment from America to Africa. | Compare shortages, waste and displacement on both sides. |
| 20 | Reverse the direction of equal money aid between Africa and America | Compare the cost and benefit in GDP and per person. |
| 21 | Apply the same catastrophe in two regions | Compare people displaced as a share of each population. Follow the gap from the GDP trend after the shock. |

Check the climate range, disaster examples and [nuclear prompt](../../prompts/nuclear.md) against their sources. Review the study behind the claim about later knowledge. Check the country coverage and weights behind the goals.

## 5. What if the referee can make a rule as the need arises?

In [Sol's world](RESULTS.md#people-get-no-new-home-in-their-own-region), 44 of the referee's 59 notes under `not_covered` concerned homes for displaced people. Players said they gave people homes in their own region. The ledger still counted them as people who needed a place.

At present, the referee can give an order under `other` up to two effects from a fixed list. We can give it more freedom in two separate tests.

| Order | Change from the current rules | What we look for |
| --- | --- | --- |
| 22 | Where no rule fits, let the referee make one from the order and the facts of the case. | Can a player do something new that another player can use or dispute later? Who first proposed it? |
| 23 | Remove the fixed effects of investment in networks. Let the referee decide the effects, their size and how long they last. Keep the cost. | Does the same investment do different things in different places? Can we trace each difference to the record? |

For row 22, take the first order in Sol's world that asks for homes at home. How many people get a home, if any? What does it cost? What evidence would make the referee refuse the claim? Keep these questions out of the prompt. We want to see which terms the referee supplies.

**First test one decision.** Give the referee the same orders and the same record three times with the current rules. Repeat with one change from the table. Compare the six decisions. Keep the answers outside the original run.

**Then compare two six-year runs.** Keep the players, referee, history, goals and seed fixed. In both runs, give the referee its earlier decisions as precedents. When a similar case returns, does it apply the same rule or explain why this case differs? Check what the players could read and whether they changed their next orders.

Both rows need new code. The referee must name the order, the facts it used, the effect and when it ends. Code must check the totals, protect private facts and apply each effect once. A replay must use the saved decision.
