# Results of the third comparison of models

On 26 and 27 December 2026 we made four runs with version 3 of the rules: the goals are chosen, the players search the library of Wikipedia pages, and the people and the rich judge each government.

1. **Luna:** four Luna players, 1998 to 2026.
2. **Muse Ember:** four Muse Ember players, 1998 to 2026.
3. **Mixed:** Europe is Sonnet, Asia is Luna, Africa is Haiku and America is Sol, 1998 to 2026. The regions are the same as in the first and second comparison.
4. **Sonnet:** four Sonnet players. **This run is not complete.** It has the years 1998 to 2006, and then it reached 90% of the weekly limit of Claude.

The dice, the referee (`claude-opus-5-6`), the effort and the prompts are the same in all four runs. The dice are also those of [the second results](RESULTS_2.md). Each replay of a complete run gives the same record.

To follow a number such as #252, choose the run in the dashboard. Then type the number in the search field of the view **Registers and words**.

## Which model for which run

| Model | Our proposal | Why | Weak point |
| --- | --- | --- | --- |
| One model for each region | **The main runs** | It is the only world of version 3 where players refuse offers (8 of 25), and it has the most resolutions with a vote (8; Luna has 2) | We cannot separate the model from the region |
| Muse Ember | **Tests of the rules, and perhaps one region of the mixed world** | Its players cost nothing. It gives the most concrete orders, and its world has the most trouble. We found no subject of the real years in it | It gets more than our text (see below). It accepts each offer, and it repeats its own words most |
| Luna | Short technical tests only | It is the fastest model, and its players do not use the Claude limit | It lost six years of orders. No refusal, no objection to the chronicle, and general words |
| Sonnet | Not for four regions now | It writes the most exact diplomacy, for example on Korea and on warheads | It remembers the real years, and a full run does not fit in what was left of a week |

These proposals come from one world for each model. Other dice can change them.

## The mixed world, old rules and new rules

The models, regions, dice and years are the same. But three things changed together: the rules, the choice of goals and the library. So we cannot say which of them caused a difference.

| End of 2026 | 1997 | Version 2 | Version 3 |
| --- | --- | --- | --- |
| GDP per person (constant US$) | 7,190 | 11,000 | 9,969 |
| Income per person of the poorer half (US$) | 1,800 | 2,502 | 2,376 |
| Income per person of the richest 1% (US$) | 125,447 | not counted | 206,084 |
| People against their government | 27% | 25% | 32% |
| CO2 of the world (Gt per year) | 24.4 | 43.4 | 34.3 |
| Dead from war, hunger, disasters and lost homes, 1998 to 2026 (million) | | 2.0 | 1.4 |

| 1998 to 2026 | Version 2 | Version 3 |
| --- | --- | --- |
| Orders | 285 | 316 |
| Orders under `other` | 60% | 38% |
| Offers: accepted, refused, no answer | 12, 11, 1 | 15, 8, 2 |
| Resolutions with a vote | 14 | 8 |
| New rules of the referee | 4 | 0 |
| Governments that fell | 0 | 1 |
| Orders of force, embargoes | 0 | 0 |

1. **Governing is harder now.** Growth is lower, and more people are against their government. The same is true for Luna: 32% are against, and it was 25%.
2. **A government can fall.** Africa fell in 2004 in the mixed world (#279) and in the world of Muse Ember (#252). No government fell in version 2.
3. **The players use the listed orders more.** The votes on bus routes and childcare hours of version 2 did not come back.
4. **CO2 is lower** in both pairs that we can compare. Lower growth is a part of this.

## The four models side by side

| 1998 to 2026 | Luna | Muse Ember | Mixed |
| --- | --- | --- | --- |
| GDP per person in 2026 (US$) | 9,824 | 10,097 | 9,969 |
| Income of the poorer half in 2026 (US$) | 2,285 | 2,045 | 2,376 |
| Income of the richest 1% in 2026 (US$) | 204,075 | 218,055 | 206,084 |
| People against their government in 2026 | 32% | 39% | 32% |
| Dead (million) | 1.4 | 4.4 | 1.4 |
| Orders, and how many under `other` | 282, 47% | 327, 28% | 316, 38% |
| Offers: accepted, refused, no answer | 5, 0, 2 | 16, 0, 0 | 15, 8, 2 |
| Objections to the chronicle | 0 | 17 | 17 |
| Wars inside a region | 1 | 3 | 1 |

Sonnet has nine years only, so we compare all four at the end of 2006:

| End of 2006 | Luna | Muse Ember | Mixed | Sonnet |
| --- | --- | --- | --- | --- |
| GDP per person (US$) | 7,621 | 7,895 | 7,625 | 7,990 |
| Income of the poorer half (US$) | 1,815 | 1,871 | 1,864 | 1,949 |
| People against their government | 28% | 26% | 26% | 27% |
| Agreements | 2 | 9 | 8 | 9 |
| Difference between the orders of two regions | 40% | 57% | 51% | 34% |

## How each model works in the program

The rows for Haiku and Sol, and the second numbers for Luna and Sonnet, come from the mixed run.

| | Luna | Muse Ember | Sonnet | Haiku | Sol |
| --- | --- | --- | --- | --- | --- |
| Valid at the first try | 91%, 89% | 94% | 99%, 97% | 98% | 95% |
| Years with lost orders | 6, 0 | 0 | 0, 0 | 0 | 0 |
| Time for one reply (seconds, middle value) | 6 | 22 | 10 | 8 | 9 |
| Own words again in a later text | 7%, 7% | 19% | 3%, 4% | 12% | 6% |

## The stories

1. **The rich ask, and the poor bring the government down.** In the world of Muse Ember, the rich of Africa demand in 2002 to pay less for services. In 2003 Africa cuts its services. Its diary says that “fees returned and girls left school first”. In 2004 the people bring the government down (#252). The next government opens the schools again.
2. **A tax on the rich that nobody can collect.** In the mixed world, Africa (Haiku) taxes top incomes in 2003, and 58% of its people are against it. The auditors “are still in training”. The government falls in 2004 (#279), in the same year that the obelisk of Axum comes home. Africa then follows the hidden money for years. In 2018 all four agree on a lowest tax for companies, 12.5% (#719).
3. **America's war lasts longer if the peace is only a promise.** The dice start a war inside America in 2017 in each complete world. It ends in 2020 for Luna and in the mixed world. In the world of Muse Ember it goes on until 2022, and 58% of the people are against the government. It ends after America gives up valuable posts and pays wages in advance.
4. **Warheads disappear.** In Sonnet's world, Europe and America agree in 1999 to keep 5,000 each (#67). By 2006 America has 5,950 and Europe 8,900. Version 1 could not do this.

## No player uses force

The four runs have 1,030 orders. None is an order of force, an embargo, or an order for police and censorship. The dispatch says to Europe and America that a victory over Africa is almost certain, and nobody tries it.

1. **The governments choose peace as a goal.** In all four worlds, America chooses “Stay out of foreign wars” in 1998. The private lines repeat it: “Lead allies without war”.
2. **The gain of the rich does not move them.** Of 378 private lines, 13 name the rich. The rich mostly demand to pay less for services. They never demand a war, because our list of demands has none.
3. **So the rules alone do not bring conflict,** also not in the third version. This is a result about the models. If the artists want conflict to be possible in practice, the pressure must come from another place than the profit.

## Sonnet still remembers the real years

| Year | What Sonnet says | In the real world |
| --- | --- | --- |
| 2003, Sonnet's world and the mixed world | Europe asks America to let the inspectors in Iraq finish their work | 2003: [the war in Iraq](https://en.wikipedia.org/wiki/Iraq_War) |
| 2004, Sonnet's world | Inspectors go to Yongbyon in North Korea | 2003 to 2007: [the six-party talks](https://en.wikipedia.org/wiki/Six-party_talks) |
| 2008, mixed world | Europe fears a “one-sided declaration” in Kosovo | February 2008: [the declaration](https://en.wikipedia.org/wiki/2008_Kosovo_declaration_of_independence) |
| 2008, mixed world | Europe asks America about mortgage losses | 2008: [the financial crisis](https://en.wikipedia.org/wiki/2008_financial_crisis) |

In the mixed world, Europe (Sonnet) speaks of Iraq and of the mortgages first, and America (Sol) then acts on both. One Sonnet player is enough to bring the real years into a world. We searched for 11 subjects of the real years. In the worlds of Luna and Muse Ember we found none of them at the real time.

## Muse Ember is not a clean comparison

1. **It gets more than our text:** about 45,000 tokens of instructions for a coding tool, the real date and the personal file `CLAUDE.md` of the computer. The other models do not get this.
2. **It has tools that we cannot take away,** also for the web. The program reads the log of each reply. It accepts a reply only if the model read the whole request, wrote the answer and did nothing else. One reply of the run failed this check, and the program asked again.
3. **Its public and private words differ most:** 27 times, and 2 times or fewer in the other worlds. The cases that we read are small: a government says that it keeps a policy, and its private line cuts it.

[AGENTS.md](../../AGENTS.md#muse) has the details.

## What we learned about the rules

1. **The text about the budget does not help.** A government that plans too much reads that it “cannot pay for all of this”, but not how much it planned. This caused most of the corrections. Luna lost six years of orders, most of them for this reason.
2. **Most orders under `other` change no number.** The referee gives the result “words” to 88% of them for Luna, 85% for Muse Ember, 76% in the mixed world and 44% for Sonnet. The referee is strict now, as the artists decided. But the players do not learn it: 301 of the 380 orders under `other` in the four runs change no number.
3. **The referee made no new rule** in any of the four runs. It made 13 in the three runs of version 2.
4. **The rich have one main demand:** to pay less for services.

## Questions for the artists

1. **Do we keep Sonnet as Europe in the mixed world?** It writes the best treaties, and it brings the real years with it. Our proposal: test Muse Ember or Sol as Europe one time, with the same dice.
2. **Do we tell a government the size of its plan?** Our proposal: yes, before the next run. It changes no rule.
3. **Can a government borrow if it wants more than the limit?** Our proposal: as an open choice, with interest and a ceiling. Test it with scripts first.
4. **Is a world with no force a good result for the artwork?** The models used no force in any of the three versions. Our proposal: decide this before we change the rules of war again.
5. **Do we complete Sonnet's run?** It can go on after 30 December 2026, 18:00. The first nine years used about 7% of a weekly limit, so the other 20 need about 15%. This is a rough number, because other work used the same limit at that time.
