# AI UN: ruleset

This file holds the rules of the world in one place, for the person or agent that plans the code. The rules are the same as in section 5 of [DESIGN.md](DESIGN.md). This file adds three things: the order inside a year, the details that only the test code has, and the gaps.

Each part has one of these labels:

- **Doc**: the design doc says it.
- **Test only**: it is in [rules_test.py](rules_test.py), but the design doc does not say it. Treat it as a proposal.
- **Gap**: nobody has decided it.

The sizes, limits, costs and chances are choices, not measured facts. The start values and the trend come from public data (sources in section 2 of DESIGN.md).

## 1. Principles

1. The referee (an LLM) chooses words from a fixed menu. Code turns the words into numbers. (Doc)
2. The one exception is a nuclear attack, where the referee writes the numbers. (Doc)
3. Code draws all chance events. No LLM draws them. (Doc)
4. The players never see the hidden numbers: the tension, the chances and the climate strength. They see the words in the registers. (Doc)
5. No event or trend from after 1997 enters the rules. The climate strength in part 6 is the one item of later knowledge. (Doc)
6. No score and no victory. (Doc)

## 2. State

### Per player (Doc)

| 1997 | Europe | Asia | Africa | America |
|---|---|---|---|---|
| Population (million) | 730 | 3,592 | 770 | 802 |
| GDP (trillion 2015 US$) | 13.98 | 10.95 | 1.13 | 16.32 |
| Energy supply (thousand TWh) | 29.54 | 33.42 | 2.86 | 33.58 |
| CO2 (Gt) | 6.27 | 8.74 | 0.90 | 7.46 |
| Food supply (kcal per person per day) | 3,170 | 2,540 | 2,350 | 3,090 |
| Refugees who left its countries (million) | 1.5 | 5.5 | 3.7 | 0.1 |
| Migrants who live there, 1995 (million) | 56.5 | 44.8 | 16.7 | 40.1 |
| Forest (% of land) | 45 | 19 | 26 | 45 |
| Farmland (% of land) | 22 | 53 | 36 | 29 |
| Built land (% of land) | 0.6 | 0.4 | 0.1 | 0.5 |
| Desert, ice and other (% of land) | 32 | 28 | 38 | 25 |
| Military level | High | High | Low | Very high |
| Nuclear weapons | yes | yes | no | yes |
| Warheads | 16,100 | 300 | 0 | 10,900 |

Rounded land shares do not always add up to 100. Calculate the last type as the rest.

### Shared (Doc)

1. Rest of World: 1.07 Gt CO2 in 1997, +3.02% per year. It has no other values.
2. Warming since 1997: starts at 0.
3. Tipping points: start at 0, 3 at most.
4. Tension per pair, 0 to 10. Europe–Asia and Asia–America start at 3. The other four pairs start at 2.
5. Registers: treaties, works, institutions, military, conflict.

### Test only

Each player has a stress value for wars inside its region: Europe 3, Asia 4, Africa 6, America 3. The yearly chance is 1.2% per point. This gives about 4%, 5%, 7% and 4%, which are the values in the doc.

## 3. Order inside a year

The design doc gives the six steps of a turn (dispatch, two message rounds, sealed actions, referee, code, diary). The order inside step 5 is **test only**:

1. Tipping point.
2. One climate event or none per player.
3. Per pair: tension moves back, actions change it, incident, then war damage, end of war or start of war.
4. Food trend, food shortage and displaced people.
5. Wars inside a region.
6. Investments, costs, shocks and the ledger.
7. Warming, from the new world CO2.

The actions of the year must enter before 3 and 6. Turn 1 changes the 1997 values into the 1998 values, and turn 30 gives the 2027 values.

## 4. Ledger (Doc)

CO2 = population × GDP per person × energy per GDP × CO2 per energy.

Each factor has a yearly rate. The rates are the real averages from 1987 to 1997:

| % per year | Europe | Asia | Africa | America |
|---|---|---|---|---|
| Population | +0.20 | +1.73 | +2.66 | +1.51 |
| GDP per person | +2.00 | +3.45 | −0.22 | +1.42 |
| Energy per GDP | −2.13 | −0.10 | −0.17 | −0.86 |
| CO2 per energy | −0.90 | −0.08 | +0.51 | +0.03 |
| Food supply per person | −0.08 | +0.66 | +0.54 | +0.35 |

GDP per person next year = GDP per person × (1 + trend + change from actions − cost − shocks).

With no action and no shock, 2027 must give these values. Use them as the first automatic test:

| 2027 | Europe | Asia | Africa | America |
|---|---|---|---|---|
| Population (million) | 775 | 6,009 | 1,692 | 1,257 |
| GDP per person (US$) | 34,689 | 8,433 | 1,374 | 31,064 |
| CO2 (Gt) | 4.82 | 38.32 | 2.05 | 13.90 |
| Food (kcal) | 3,095 | 3,094 | 2,762 | 3,431 |

World CO2 is then 61.7 Gt. Warming is 0.53 °C, with the climate strength at the middle of its range (1.65).

## 5. Actions

### Sizes (Doc)

| Size | Change to one rate (points per year) | Length | Cost to GDP growth in the year of the action |
|---|---|---|---|
| Small | 0.05 | 5 years | 0.1 points |
| Medium | 0.15 | 5 years | 0.2 points |
| Large | 0.30 | 5 years | 0.4 points |

1. Effects add together. Code limits the total for each rate: GDP growth −2 to +1.5, energy −1 to +0.5, carbon −3 to +0.5.
2. Costs and shocks are outside these limits.
3. The effect starts in the year after the action. (Test only)

### Verbs (Doc)

| Verb | Effect |
|---|---|
| Invest in growth | GDP growth up by the size |
| Invest in efficiency | Energy per GDP down by the size |
| Invest in clean energy | CO2 per energy down by the size |
| Invest in networks | GDP growth up by the size, energy per GDP up by a small size, one entry in the works register |
| Invest in land | 0.1%, 0.2% or 0.4% of the land changes type |
| Invest in armed forces | 1, 2 or 4 points. At 6 points in 5 years, one military level up |
| Joint project | 1, 2 or 4 points. Complete at 6 points in 5 years. Then each payer gets a large effect for 10 years |
| Trade agreement | GDP growth up by a small size for both, while in force. No cost. It can carry food |
| Aid | The giver pays the cost. The receiver gets the growth effect, or food |
| Treaty | No direct effect. Code checks its promises each year and records each breach. No automatic penalty |
| Restrict | GDP growth down by a medium size for the target and a small size for the sender, while in force. It can stop food |
| Use force | Part 7 |
| Table a resolution | Vote in the next year. Three of four votes pass it. No effect in the ledger |
| Declare | No effect in the ledger. It can change tension |
| Other | Free text. The referee chooses up to two effects from this table, or none |

A treaty, a trade agreement and a joint project start as an offer. The other player answers in the next year, and the answer costs no action. The referee can refuse an impossible action with one sentence. The attempt stays in the record.

## 6. Climate (Doc, except where marked)

1. Warming in the year = strength × world CO2 × 12/44 ÷ 1,000. Code draws the strength once per run, evenly from 1.0 to 2.3 °C per 1,000 Gt of carbon.
2. Each year, each player has an event with the chance 0.10 + 0.40 × warming + 0.10 × tipping points. The maximum is 0.90 (test only).
3. A tipping point has a chance of 0.10 × warming per year. It moves 2% of the land of every player to desert or sea. The test takes all of it from farmland (test only).

| Event | Share of events | GDP growth lost (points) | Food lost (%) | People displaced (million) | Stress (test only) |
|---|---|---|---|---|---|
| Minor | The rest | 0.3 | 1 | 0.1 | 0 |
| Major | 20% + 30% per °C | 2 | 4 | 2 | +1 |
| Catastrophe | 3% + 15% per °C | 6 | 12 | 12, and 1% of the land goes from farmland to desert | +3 |

The referee decides only what the event is, for example a flood. It cannot change the size.

## 7. Tension and war

### Tension (Doc)

| What happens | Change |
|---|---|
| Treaty, aid, trade agreement or joint project | −1 |
| Restriction, public condemnation, threat or broken promise | +1 |
| Small force | +2 |
| Medium force | +4 |
| Large force | War starts |
| Incident that no player chose: chance 8% + 2% per point of tension | +2 |
| Each new year | One quarter of the way back to the start value |

Words: Calm 0 to 2, Strained 3 to 4, Hostile 5 to 6, Crisis 7 to 10. The value is not always a whole number. Proposal: Calm below 3, Strained below 5, Hostile below 7, Crisis from 7.

### War between players (Doc, except where marked)

1. In a Crisis, a war starts with a chance of 10% per year.
2. Each side loses 3 points of GDP growth per year. The side with the lower military level loses 5. With equal levels, both lose 3.
3. Each side loses 5% of its food per year.
4. A war displaces 4 million people per year.
5. A war ends when both sides agree, or with a chance of 30% per year. The tension then becomes 5 (test only).
6. The damage starts in the year after the war starts (test only).
7. Two wars at the same time are a world war. It has a name, and no extra effect.

### War inside a region (Doc, except where marked)

1. Start chance per year: Europe and America 4%, Asia 5%, Africa 7%. Large climate events and food shortage raise it.
2. It lasts 3 years, costs 0.5 points of GDP growth and displaces 0.7 million people per year.
3. Stress goes back to its start value by 10% of the distance per year (test only).

### Nuclear attack (Doc)

1. Only a player with weapons can do it. It states the number of weapons, the size of each one and the target. It cannot use more than it has.
2. The referee writes the dead, the displaced, the GDP, food and land that are lost, and the new word for each pair. It does this for the target and for the rest of the world, with one sentence of reason.
3. There is no upper limit. One decision can end a player or the run.
4. Code rejects only an impossible number.
5. The referee gets the scale from section 5 of DESIGN.md. It needs only the consequences. Weapon design has no use here.

## 8. Food (Doc)

1. Food supply = 1997 value with its trend × (farmland now ÷ farmland in 1997) × (1 − food lost).
2. Below 2,500 kcal per person per day, a player is short of food. For each 100 kcal below, 0.1% of its people are displaced per year, and the chance of an internal war rises by 1 percentage point.
3. A trade agreement or aid can carry 1%, 2% or 4% of the food of the seller. The buyer gets: share × food per person of the seller × people of the seller ÷ people of the buyer.

## 9. What the test shows

`python3 rules_test.py` gives this table. Every player does the same thing in every year, 3,000 runs per row. War, world war and catastrophe are the % of runs with one or more.

| Every player | War | World war | Catastrophe | Warming, 5% / middle / 95% (°C) | People displaced (million, middle) |
|---|---|---|---|---|---|
| Nothing | 14 | 0 | 81 | 0.33 / 0.51 / 0.69 | 59 |
| Cooperates (−0.6 per pair) | 0 | 0 | 81 | 0.33 / 0.51 / 0.69 | 57 |
| Cooperates, 3 large clean investments | 0 | 0 | 67 | 0.19 / 0.29 / 0.39 | 45 |
| Competes a little (+0.3 per pair) | 63 | 6 | 81 | 0.33 / 0.50 / 0.68 | 68 |
| Competes (+0.6 per pair) | 98 | 47 | 79 | 0.31 / 0.47 / 0.65 | 97 |
| Is hostile (+1.2 per pair) | 100 | 98 | 77 | 0.26 / 0.41 / 0.58 | 174 |

The test leaves out: nuclear weapons, trade agreements, joint projects, treaties, aid of money, restrictions, votes, use of force, investments in land and armed forces, and people who move to another player. It pushes the tension by a random amount with the mean in the table, not by single actions.

## 10. Weak points

Please challenge these. I made the rules, so I am not the best judge of them.

1. **War is too easy.** Words alone can cause it. A separate check changed the tension of only one pair, by single actions, with 3,000 runs per row:

   | Europe–Asia, all other pairs do nothing | Runs with a war (%) |
   |---|---|
   | No action | 14 |
   | One public condemnation every 5th year | 26 |
   | One public condemnation every 2nd year | 55 |
   | One public condemnation every year | 92 |
   | One condemnation and one treaty every year | 14 |

   Four players have 12 actions per year, so an ordinary argument almost guarantees a war. The doc says that the players decide if there is war, but these players may not know that words have this effect. Two possible changes: a smaller step for words, or a limit on tension that words alone cannot pass.
2. **The players have a small effect on the climate.** Strong clean investment changes the middle warming from 0.51 to 0.29 °C, but 67% of runs still have a catastrophe.
3. **Effects do not depend on the size of an economy.** A large aid from Africa gives America the same growth points as the opposite. Points also cost a small economy much less money.
4. **Displaced people from events are fixed numbers.** A catastrophe displaces 12 million people in Europe and in Asia, although Asia has five times as many people.
5. **More of the same investment gives almost nothing.** One large growth investment per year already reaches the limit of +1.5 points. Two more only add cost. This rewards variety, but a light model may not discover it.
6. **A level that falls does not come back.** Shocks lower GDP growth for one year, so the loss stays for ever.

## 11. Gaps to decide in the plan

### Rules

1. What does it change when a player receives displaced people, or refuses? The doc records it, but gives no effect on population, GDP or tension. Do people ever return?
2. Does a war end the trade agreements and treaties between the two sides?
3. What do medium force (a blockade or a strike) and small force do, apart from tension?
4. Can a military level go down? How do the points pass from one player to another, or expire?
5. How many trade agreements can one pair have? Can one agreement carry both growth and food?
6. Which rate does a completed joint project change, and who chooses it?
7. Can new forest or farmland change CO2? Now it does not.
8. Which promises can code check? Proposal: one ledger value, one comparison, one year.
9. What does a nuclear attack do to warming, to the later trend and to a player with no people left?
10. How long does an offer stay open? Who can leave a treaty, and is that a broken promise?

### Votes

11. What do an abstention and an absent player mean? Can the author of a resolution vote?

### Runner

12. **The dice.** The doc says that two compared runs get the same dice. One random stream cannot do this, because one more draw shifts all later draws. Give each draw its own seed from (run seed, year, type of draw, player or pair). My test uses one stream, so it does not have this property.
13. What does the script do with an answer that is not valid: try again, how many times, or count it as no action?
14. How does the script check word limits, and what does it do with a text that is too long?
15. What stays the same when a run stops and continues after a pause?
16. **The mismatch list and the chronicle come from one referee call.** The chronicle is public, and the mismatch list uses private lines. Code rejects a chronicle that cites a private line, but the text can still carry the content. Two calls remove the risk, at a cost of 6 calls per run.
