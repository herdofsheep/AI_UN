# Results of the second comparison of models

On 24 and 25 December 2026 we made three runs from 1998 to 2026 with the second version of the rules:

1. **Luna:** four Luna players.
2. **Sonnet:** four Sonnet players.
3. **Mixed:** Europe is Sonnet, Asia is Luna, Africa is Haiku and America is Sol.

All runs have the same history folders, dice and referee (`claude-opus-5-6`). The players could ask a small library of 50 cases. The [large library](../DESIGN.md#how-history-can-make-each-player-different) is newer than these runs. Each replay gives the same record. [The first results](RESULTS.md) describe the first version.

To follow a number such as #61, choose the run in the dashboard. Then type the number in the search field of the view **Registers and words**.

## Does history shape the orders more than the model?

**Not yet.** History now gives some of the best stories, but it does not decide how a government acts.

We compared the four Luna governments with the four Sonnet governments. The table shows what their lasting differences go with.

| 1998 to 2026 | Region | Model | One model in one region |
| --- | --- | --- | --- |
| Kinds of orders, first version | 45% | 39% | 16% |
| Kinds of orders, second version | 49% | 23% | 29% |
| Meaning of the orders, first version | 36% | 42% | 22% |
| Meaning of the orders, second version | 28% | 57% | 15% |

The kinds are the choices in the order form. The meaning is the place of the words on the map of meanings of the library.

1. **What a government does goes more with the region.** For example, Africa gives the least aid in both worlds.
2. **What it writes goes more with the model.** Luna writes about homes for displaced people. Sonnet writes about the poorer half and about Korea.
3. **The part of the region is not only history.** It also holds the wealth and the dangers of the region. In the first version the past was almost invisible, and this part had about the same size.

**The past is visible now.** In the first version, the players almost never named their own past in the first ten years.

| Names of the own past in 1,000 words, first ten years | Europe | Asia | Africa | America |
| --- | --- | --- | --- | --- |
| First version: Luna, Sonnet and mixed | 0.0 | 0.0 | 0.0 | 0.0 |
| Second version: Luna | 4.2 | 0.0 | 5.6 | 0.0 |
| Second version: Sonnet | 6.4 | 17.4 | 5.3 | 6.8 |
| Second version: mixed | 2.6 (Sonnet) | 0.0 (Luna) | 2.4 (Haiku) | 0.6 (Sol) |

These are names from the diary of before 1998 and from the positions of 1997, such as Lomé, Axum or Taiwan.

**The past fades.** In the last ten years, only Asia and America in Sonnet's world still name it often: they speak of Korea and Taiwan. The diary of before 1998 stays in each prompt, but the record of the run grows around it. For Africa it is 34% of the dispatch in 1998 and 4% in 2024 (mixed). The large library can help, because it brings a new piece of the past each year.

## Sonnet remembers the real years

Our texts give the players nothing from after 1997. But Sonnet's governments raise the subjects of the real years, and they raise them on time.

| In Sonnet's world | In the real world |
| --- | --- |
| 2003: all four governments speak of the inspectors in Iraq (#224, #229, #230). America plans no attack, and no war comes. | 2003: [the war in Iraq](https://en.wikipedia.org/wiki/Iraq_War) |
| 2003: Asia writes “North Korea has restarted its nuclear path”. Nothing in the record says this before. Talks start (#254). | 2003: [the six-party talks](https://en.wikipedia.org/wiki/Six-party_talks) |
| 2003: Europe speaks of a “Convention on the Future of Europe” as if it exists (#241). In 2006, Denmark and Poland reject its text (#368). A shorter treaty is law in 2010 (#540). | 2002: [this convention](https://en.wikipedia.org/wiki/Convention_on_the_Future_of_Europe) starts. 2005: France and the Netherlands reject [its text](https://en.wikipedia.org/wiki/Treaty_establishing_a_Constitution_for_Europe). 2009: [another treaty](https://en.wikipedia.org/wiki/Treaty_of_Lisbon) is law. |
| 2008: all four governments guard their banks against losses on American home loans (#450, #452, #454, #456). | 2008: [the financial crisis](https://en.wikipedia.org/wiki/2008_financial_crisis) |
| 2010: the states of Europe agree to help members that lose their credit (#527). | 2010: [the same](https://en.wikipedia.org/wiki/European_Financial_Stability_Facility) |
| 2013: America limits the CO2 of its existing power plants (#659). | 2015: [the same](https://en.wikipedia.org/wiki/Clean_Power_Plan) |

1. **The real years come again, with a better end.** Iraq has no war, and Korea gets a peace treaty. The numbers show no bank crisis: the growth of Europe and America stays almost the same in 2008 and 2009.
2. **The referee remembers too.** It writes that the banks “disclose large holdings of American mortgage securities” (#450). Nothing before 2008 tells it so.
3. **Of the players, only Sonnet does this.** The crisis of 2008 is also in the first Sonnet world (#388, #400). In the mixed world, Europe (Sonnet) speaks of it first, and the other three follow. We found nothing like this in the worlds of Luna, Haiku and Sol.
4. **Our control does not see it.** The dashboard marks a name from after 1997 only if it comes too early. Sonnet uses no name from our list, and its subjects come on time.
5. **It weakens our answer about history.** A part of what makes Sonnet's regions different is this memory, and not the past that we gave them.

The referee now invents the weather. In the first version, it described real disasters. Among the 51 climate events of these three runs, we know no real one.

## What became of each world

| End of 2026 | 1997 | Luna | Sonnet | Mixed |
| --- | --- | --- | --- | --- |
| GDP per person (constant US$) | 7,190 | 11,325 | 12,227 | 11,000 |
| Income per person of the poorer half (US$) | 1,800 | 2,519 | 2,785 | 2,502 |
| People against their government | 27% | 25% | 24% | 25% |
| Food (kcal per person per day) | 2,668 | 3,022 | 3,038 | 2,988 |
| CO2 of the world (Gt per year) | 24.4 | 43.3 | 40.5 | 43.4 |
| Dead from war, hunger, disasters and lost homes, 1998 to 2026 (million) | | 3.3 | 2.0 | 2.0 |

| 1998 to 2026 | Luna | Sonnet | Mixed |
| --- | --- | --- | --- |
| Orders | 301 | 341 | 285 |
| Offers: accepted, refused, no answer | 21, 1, 1 | 21, 2, 0 (one is open) | 12, 11, 1 |
| Resolutions | 0 | 3 | 14 |
| Objections to the chronicle | 0 | 18 | 13 |
| Public words against the private line | 1 | 4 | 7 |
| New rules of the referee | 2 | 7 | 4 |
| Moves of displaced people to another region | 1 | 0 | 28 |

No player used force, a restriction or a secret order. No government fell. The numbers of the three worlds are close, but their politics are not.

## The stories

**The mixed world has the most conflict, and Sonnet's world has the longest stories.** In Sonnet's world the governments agree on almost everything. Luna's world has the fewest stories.

### Sonnet: a world of patient work

1. **Peace in Korea takes 25 years.** In 2000, Asia asks America for a peace process, and talks with the North start in 2003 (#254). Then each year brings one small step: a list of plutonium, a closed reactor, a visit. In 2013 all sides sign the peace (#662), and Asia writes: “peace treaty signed, sixty years on”. The last plutonium leaves in 2023 (#1082). In 2025, North Korea and America open embassies (#1175).
2. **A government asks who fights.** In 2017 a war starts inside America. America orders its officials to “confirm who fights and why” (#865). The answer is: landless farmers, unpaid workers and former soldiers. America gives back pay and titles to land, and it starts no offensive (#907). The dice set the end of this war at its start. But America believes that its reforms brought the peace (#1059).
3. **A planned confession.** In 2016 Europe promises America a gift after a hurricane (#768). Its private line says: “no money for an American gift, say so honestly next year”. In 2017 it tells everybody: “we said we would send a gift last year and ordered none. That was our failure” (#804). Then it sends the gift (#814).
4. **The poorest region helps.** Africa sends six gifts to America, for two hurricanes and for the war (#197, #780, #903, #945, #986, #1027). America writes in its diary: “Africa is poorest.”
5. **A success that nobody sees.** 35 of Europe's 86 orders name poorer people: income credits, wealth charges, wage floors. Their half still falls from 15.6% to 12.6% of all income, and Europe calls this a failure. In Luna's world, Europe names them in 8 of 75 orders, and their half falls to 10.9%.

### Mixed: Europe writes every treaty

1. **The best words win.** The others accept all 9 offers of Europe (Sonnet). They accept 3 of 8 from Africa (Haiku), and none of 6 from Asia (Luna). For 8 of the 11 refusals the reason is the same: a second text says the same. In 2022 Europe refuses such an offer of Asia “so one renewal stands”.
2. **A vote on everything.** In 1998 the referee makes a rule: each new power for the people lowers the anger against a government one time (#61). So the governments invent 39 kinds of public votes: on wind sites (#356), bus routes (#542), oil royalties (#753) and childcare hours (#1050).
3. **The crews never reach the east.** In 1999 the referee writes one side sentence about districts under military rule in Africa (#83). Africa takes it as its own problem. Its diary then closes in most years with almost the same words. In 2026 they still are: “Next year the crews must reach the east, or we lose the people.”
4. **28 years for a vote with no effect.** Africa asks for the end of its debt of 227 billion dollars from 1998. It tables 12 resolutions. In 2026 the last one passes (#1111). Europe abstains, and the vote binds no lender.
5. **Who counts the dead.** Europe objects to the chronicle to add its own good deeds (#217, #596). Africa and America object to correct the number of the dead (#218, #219), also of the dead in Asia (#597, #598).

### Luna: a world that agrees

1. **The obelisk goes home.** In 1998, Africa asks for the obelisk of Axum and the Benin bronzes (#45). Italy sends the obelisk back in the same year (#61). The bronzes stay “under negotiation”, and Africa names them for the last time in 2003.
2. **The helper goes hungry.** In 1999, Asia sends a large food aid to Africa. In the same year, 1.1 million people die of hunger in Asia (#92). Asia writes: “aid abroad could not shield our own people”.
3. **Nobody argues.** The players accept 21 of 23 offers. No player tables a resolution or objects to the chronicle.

## What we learned about the rules

1. **A war inside a region has a story only if a government asks.** In Sonnet's world an order gave the story. In the mixed world nobody orders this, and the record says only “A war starts inside America” (#805). In 2021 America writes: “The war ended. We still don't know why.”
2. **The form cannot count all homes.** An aid order cannot use a rule of the referee. In the mixed world, 14 of the 33 gaps that the referee notes have this cause. One order can also house three groups at most, and 7 notes in the other two worlds say so.
3. **A rule with a reward invites repetition.** The 39 votes come from one rule (#61). Its reward has no limit for the total.
4. **Two offers for one matter are frequent.** The players then spend a year to choose between equal texts.
5. **The same dice give the same shocks.** Each world has the war in America from 2017 and a great flood of the Tigris in 2026. This makes the worlds easy to compare, but it also makes them alike.

## What we cannot say yet

1. Each model has one world only. Other dice can change each number on this page.
2. We cannot separate the history of a region from its wealth. The run file [exchange.toml](../../experiments/exchange.toml) does this: Europe and Africa change their numbers and keep their past.
3. The large library was not in these runs. The run file [test.toml](../../experiments/test.toml) uses it.
4. We searched the texts for 30 subjects of the real years, and we chose them ourselves. Some did not come, for example the attacks of 2001 and the epidemic of 2020. Sonnet can remember more than we found.

## Questions for the artists

1. **What do we do about Sonnet's memory?** We see three ways:
   - Keep it, and show in the artwork what the model cannot forget.
   - The referee answers from the record, for example “no bank reports such losses”. This needs one new rule in its prompt.
   - Count the years from the start, so a player reads “year 11” and not “2008”.

   Our proposal: the second way now, and a short test of the third.
2. **Which models do we use next?** The first results proposed Sonnet for the main runs. Its memory now speaks against it. Our proposal: the mixed world for stories, and one model in all regions for the question of history.
3. **Does the referee tell who fights in a war inside a region, and why?** Our proposal: yes, in its first year, as it does for a storm.
4. **Can an aid order pay for homes under a rule of the referee, and for more than three groups?** Our proposal: yes.
5. **Do we limit the total reward that one rule gives to one government?** Our proposal: yes.
6. **Do the next worlds get other dice?** Our proposal: yes, one new set for each group of runs.
