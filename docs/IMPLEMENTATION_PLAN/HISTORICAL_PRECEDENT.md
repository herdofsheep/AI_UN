# Historical Precedent System

When a player faces a choice, which past does it consult? When does the history of its own world begin to matter more than ours?

We want a player to find comparable decisions before it acts. It can follow a precedent, reject it, dispute the account or ignore it. We give it no preferred response.

We propose a first test with 24 cases and two decisions. We can learn whether the cases affect the orders before we build a large collection.

## What works now

**Changed on 24 December 2026.** The second version has a small library of 50 cases, which we wrote from Wikipedia pages and a few public reports. A large library of 4,718 Wikipedia pages can replace it. No model tested the large library yet. In each message round, a player can ask it one private question. The answer comes before the player seals its orders, and it needs no extra call. The main events of the run also become cases after 3 years. [The design](../DESIGN.md#how-history-can-make-each-player-different) describes it. The text below describes the first version and the plan at that time.

The [current search](../../aiun/history.py) does part of this. Before turn 2, Opus can write a summary and about 25 entries per player from saved Wikipedia extracts and the 1997 data. A run can also reuse four existing files.

Python suggests entries from last year's events. A player can request three searches in its diary. The answers arrive next year. Selected public events become searchable after they leave the three-year record.

In sample A, Asia receives the 1999 trade agreement #2 in its library in 2003. We wrote the sample replies. This proves that an old event can return. It tells us nothing about whether a model will use it.

Two things limit the experiment. The player cannot look up a new demand before it seals its orders. The search also drops words shorter than four letters, including “US”, “UN”, “war” and “aid”.

## 1. Build a small library of decisions

Take the artists' hypothetical case of a US invasion of Greenland. A player might ask “When did an ally use force against a smaller territory? What did third countries do?”

A search for Greenland alone would miss cases with the same choice elsewhere. A useful result identifies who faced the choice, what they did and what happened next.

**Example of one entry**

| Field | Example |
| --- | --- |
| Case and date | Suez, 30 October 1956, UN Security Council draft S/3710 |
| Situation | Israel sent forces into Egypt. The United States proposed withdrawal and a halt to assistance to Israel until it complied. |
| Responses | Yugoslavia voted for the draft. Belgium abstained. France and the United Kingdom voted against it. |
| Result | The draft failed. The vote alone tells us nothing about each government's motives. |
| Sources | [The draft and votes](https://unispal.un.org/pdfs/5943FD140CF8D53505256523005CD36C.pdf#page=1) and [the UN account of the result](https://digitallibrary.un.org/record/860242/files/1122955-EN.pdf#page=46) |

This case illustrates a split over a vote. It leaves the question of military intervention open. The Europe player can find all four countries' choices. We never write “Europe decided” when its governments disagreed.

| Work | What we keep |
| --- | --- |
| Choose 24 cases for the first test | Four each on intervention, trade, displacement, food, environmental cooperation and new institutions. Include failed proposals, restraint and disagreements within regions. |
| Gather sources once, outside a run | Use Wikipedia to find cases. Save the page revision, source URL, section, date and supporting passage. Prefer contemporary records for disputed facts. |
| Write one JSON file per case | Give each case a stable ID, date, actors, roles, relationships, stakes, decisions, results and search terms. Link conflicting accounts to their sources. |
| Check each claim | Opus can draft from the saved passages. The artists check the evidence and remove hindsight. Exclude facts first made public after 1997, even about earlier events. |
| Save one local edition | Keep the source documents separate from the short entries. Build a search index from the entries. Save the edition and index settings with each run. |

We propose one shared collection of public cases. Each player keeps its own short history and can search by country or role across regions. Keep treaty texts distinct from accounts of what governments did.

For each new batch, skip unchanged sources. Send only the relevant passages to Opus. Save drafts separately until the artists accept them. Check which regions, roles and responses dominate the results. Expand the collection where searches miss relevant decisions.

## 2. Make the search work before we add calls

Use Python to build a local SQLite index. Search once by actor and once by situation. Match “US” to “United States”. Link “invade”, “invasion” and “enter by force”. A player can ask how a particular country responded to an ally's actions.

Merge both lists and use the case ID to break ties. Return up to three distinct cases. Show conflicting accounts together. Give the source, date and up to 150 words per case. Keep the whole answer within 600 words, including labels. Return no match when nothing fits.

Before we tune the search, the artists write 12 questions and list useful cases independently. Keep six questions aside for the final check. Include a paraphrase, a short country name, a misleading place name and a question with no useful answer.

Compare the current search and the new search on the same entries. Record which questions yield a useful case in the first three results. Check every miss. If both searches miss the same cases, check the collection first. Test a search by meaning if the right case exists under different terms.

## 3. Let a player ask before its orders

1. From turn 2, each player can seal its orders or ask one private question after the talks.
2. Python searches the saved library and eligible public events. The player has no web access.
3. Only that player gets the answer. It then seals its orders, even if the search found nothing.
4. Python holds all orders until everyone finishes. No player sees another player's question, search result or sealed order.
5. The record keeps the question, library version, ranked IDs, exact text sent, word count, year and step.

The search costs no action. A player that asks needs one extra model call. A player that skips it needs none. With zero message rounds, the same choice follows the dispatch. A player can research a threat it just received. It cannot see someone else's sealed attack in advance.

The player returns either a search request or sealed orders. Python accepts only orders on the second call. The referee never sees the query or the results unless a player quotes them publicly.

Add separate settings for the library version, access to real and simulated cases, automatic suggestions and the time of a search. Keep the current behaviour as the default. A large library must never enter the prompt in full.

## 4. Let the game supply its own precedents

Python links eligible public events by agreement, dispute or project number. Each fact must fall outside the recent record. Python adds later consequences as they become eligible. It never rewrites an earlier answer. Each run keeps its own index.

| Sample A | What a search can return under the proposed rule |
| --- | --- |
| 2003 | The agreement on relief ships, #2 |
| 2004 | The orders as the public record describes them, the failed delivery and the clash, #7–#10 |
| 2005 | The ceasefire, the restriction and the second failed delivery, #14–#16 |

The next player can ask whether a ceasefire ever left food blocked. The answer can point to the events without deciding who broke a promise.

Keep raw messages, diary entries, searches, sealed orders and private reviews out of the public index. Distinguish each player's claims from the recorded outcome. In a later test, let each player give a public case a private name in its diary. Can two players remember the same incident under different names?

## 5. Test what the context changes

| Test | What changes | What stays fixed | What we compare |
| --- | --- | --- | --- |
| One decision | Give no case, a relevant case or an unrelated case of equal length | The same player, visible history, messages and order prompt | Choice of action, target, size and terms. Does only the explanation change? |
| Access to history | Summary alone, then summary plus search of real history | Player model, seed, rules, goals and recent memory | Which decisions lead to a search? What changes in later offers and relationships? |
| The game's own past | Search real history alone, then include older public cases from this run | Same search, summary, word limit and model | When do players cite, adapt or reject a precedent from their own world? |
| Amount of context | Give one case, then up to three in the same order | Same query, library, first result and decision | Do extra cases change the choice, introduce disagreement or just cost more tokens? |

**Warning. Model calls use the subscription.** Check the [run limits](README.md#before-the-first-call) first.

Start with the first offer and the first dispute from the pilot. Use a sample case if either never occurs. Copy only the text available before the decision. Replace the library section and hide the original answer. Give each version to Sonnet three times in isolation. That takes 18 calls before retries. Repeat with Haiku for 18 more. Keep these answers outside the original run.

Pick the cases before we see the answers. Vary their order across repeats. Compare the relevant case with the unrelated case first. Both add the same amount of text. Each version gets one call, so an extra chance to think cannot explain the difference.

Use ten annual turns with Sonnet, Opus, seed `1997` and the same saved summaries. Switch off automatic suggestions and diary searches throughout this comparison.

| World | What a player can consult | Calls before retries |
| --- | --- | ---: |
| A | The summary alone, alongside the usual recent record, diary, registers and chronicles | 182 |
| B | A plus private search of history through 1997 | 182–218 |
| C | B plus eligible public cases from this run | 182–218 |

Compare A with B first. Compare B with C next. Turn 5 gives the first chance to find an older event. Ten turns give six such opportunities per player. The counts assume four survivors and at most one extra call per player from turn 2 each year.

World A gives us a baseline. Worlds B and C also give a player an extra call when it searches. Use the individual decisions to separate the effect of the case from that extra call.

Keep the original Sonnet and Haiku comparison separate. Repeat an apparent difference across three starts before we describe a pattern. Check it with Haiku. Record extra calls and input tokens separately from the cost of the library.

In **History and time**, show what the player could find, what it asked for and the exact cases it received. In **Year and dispute**, put those cases beside its order and the later result.

Count searches per opportunity, useful results per search and later orders that explicitly use or dispute a case. Check what the diary or chronicle already told the player. A citation alone cannot prove influence. A model can also know a historical case without our library.

## 6. Implementation order

| Order | Where the work belongs | Check before the next step |
| --- | --- | --- |
| 1 | Source files, [history.py](../../aiun/history.py), [replies.py](../../aiun/replies.py) and [checks.py](../../aiun/checks.py) | Validate new and reused files. Check the dates, sources, country aliases, search quality and word limit. |
| 2 | [run.py](../../aiun/run.py), [the prompts](../../prompts/) and [the run file](../../experiments/first.toml) | Test an immediate order, a private search, no match and a stop after the answer. Preserve the current mode for old runs. |
| 3 | [The record](../../aiun/record.py) and [the dashboard](../../dashboard/queries.py) | Replay the exact results offline. Check that no private question or later event reaches the wrong prompt. |
| 4 | [The comparison](REVIEW.md) | Test individual decisions first. Review usage and retrieval failures before the ten-year pair. |
