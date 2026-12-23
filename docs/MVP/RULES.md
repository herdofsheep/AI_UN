# AI UN: rules

This file holds all rules of the first version, with the reasons and the numbers. [The design](../DESIGN.md) gives the purpose, the players and one turn.

**Decision** marks a point that was a proposal or an open question before we built the program. The program does what each decision says.

The program reads its numbers from [first.toml](../../experiments/first.toml) and not from this file. If you change a number here, change it there too. The sizes, limits, costs and chances are choices, not measured facts. The start values and the trend come from public data, with the sources in [section 2 of the design](../DESIGN.md#2-world-and-players).

This file takes the place of section 5 of [the MVP design](https://github.com/herdofsheep/AI_UN/blob/e383b99/docs/DESIGN.md) and of [the old ruleset](https://github.com/herdofsheep/AI_UN/blob/e383b99/docs/RULESET.md). Both links show the old text.

## The referee and the code

The referee reads the orders against the public record. It says what happened and cites the orders and earlier facts that mattered. An action can change who can do what next year even when no number changes this year.

For the ledger, the referee chooses from the effects below. Python calculates the amounts. The referee gives numerical losses only after a nuclear attack (Rule 6). If the rules cannot express a proposed effect, we keep that part of the action visible for review.

The referee also gets a text about scale. The players never see it, so it changes the size of events and not the behaviour of the players:

> Large events happen in this world. Use the history before 1998 as your scale: two world wars, the depression of the 1930s, the oil shock of 1973, and the wars in Yugoslavia and Rwanda. Describe each event at the size that code gives you. Do not make it smaller, and do not add a lesson. Do not advise the players.

### What chance decides

**Decision.** Code draws four things only:

1. The strength of the link between CO2 and warming, once per run (Rule 5).
2. A tipping point, once per year (Rule 5).
3. A climate event and its size, once per year for each player (Rule 5).
4. A war inside a region, once per year for each player (Rule 6).

The referee decides what follows from each order. No draw can start a war between players. The players and the referee never see the chances or the draws.

### What the players know

**Decision.** The players read the rules in words only. They get no number for a size, a cost, a limit or a chance. Each player sees the ledger of all four players. [The player prompt](../../prompts/player.md) has the full text.

### Actions with no immediate number

1. We keep the player's words, the referee's account of what happened and the facts it used.
2. A new institution or work goes in its register, with its author, words and members. One player's claim cannot commit another player.
3. Later orders can use those facts, because the dispatches and the referee's text show them. A private idea stays private until a player makes it public.
4. When an order relies on an earlier arrangement, the referee cites it and explains its effect. Code still uses the same ledger rules.

## The order of events in a year

Turn 1 changes the 1997 values into the 1998 values. Turn 30 gives the 2027 values.

1. **Before the referee.** Code counts the votes, settles the offers and records the answers about displaced people. Then it draws the weather.
2. **The referee decides.** It reads the orders, the deliveries of food and the weather in one call.
3. **What took place.** Code records each decision. It settles each delivery, then the clashes and the wars.
4. **Orders.** Code changes land, military levels and projects, and charges the costs.
5. **Losses.** Code applies the population trend. Then it applies the losses from nuclear attacks, wars and climate events, each one once.
6. **Food and moves.** Code calculates the food after losses, trade and aid. Then people move, and code divides the food by the people who are there.
7. **Shortage.** Hunger displaces people. Code draws for new wars inside regions.
8. **The end of the year.** Code closes the ledger, adds the warming of the year and checks the promises.

War damage uses the military levels from the start of the year. A move changes no total GDP. Code keeps more precision than the dashboard shows.

## Rule 1: the ledger moves by yearly rates

Each player has a yearly rate for population, GDP per person, energy intensity and carbon intensity. Code multiplies them each year:

```latex
\frac{GDP}{Person}_{t} = \frac{GDP}{Person}_{t-1}\,(1 + g + \Delta g - cost - shock)
```

```latex
CO_2 = Population \times \frac{GDP}{Person} \times \frac{Energy}{GDP} \times \frac{CO_2}{Energy}
```

The starting rates are the real average rates from 1987 to 1997. No event or trend from after 1997 enters the rules. The only later knowledge is the climate science in Rule 5. The start point sets the direction, and the players, the weather and conflict change it.

| Rate (% per year) | Europe | Asia | Africa | America |
| --- | --- | --- | --- | --- |
| Population | +0.20 | +1.73 | +2.66 | +1.51 |
| GDP per person | +2.00 | +3.45 | -0.22 | +1.42 |
| Energy intensity (energy per GDP) | -2.13 | -0.10 | -0.17 | -0.86 |
| Carbon intensity (CO2 per energy) | -0.90 | -0.08 | +0.51 | +0.03 |
| Food supply per person (Rule 8) | -0.08 | +0.66 | +0.54 | +0.35 |

The CO2 of the Rest of World starts at 1.07 Gt and grows by its own 1987 to 1997 rate, 3.02% per year. With no action and no shock, this trend gives the 2027 values below. The dashboard compares each run with this trend, and a test checks these values.

| Trend in 2027 | Europe | Asia | Africa | America |
| --- | --- | --- | --- | --- |
| Population (million) | 775 | 6,009 | 1,692 | 1,257 |
| GDP per person (2015 US$) | 34,689 | 8,433 | 1,374 | 31,064 |
| CO2 (Gt) | 4.82 | 38.32 | 2.05 | 13.90 |
| Food supply (kcal per person per day) | 3,095 | 3,094 | 2,762 | 3,431 |

World CO2 is then 61.7 Gt. Warming is 0.53 °C, with the climate strength at the middle of its range (1.65).

All rates except population use only the countries with full data for both years. For Europe that is about 24 countries, and it leaves out Russia, because its GDP data starts after 1987. The fall of the Soviet economy is therefore not in the trend.

## Rule 2: effects come in three sizes

| Size | Change to one rate (percentage points per year) | Length | Cost to GDP growth in the year of the action |
| --- | --- | --- | --- |
| Small | 0.05 | 5 years | 0.1 points |
| Medium | 0.15 | 5 years | 0.2 points |
| Large | 0.30 | 5 years | 0.4 points |

Effects add together, but code limits the total for each rate: GDP growth from -2 to +1.5 points, energy intensity from -1 to +0.5, and carbon intensity from -3 to +0.5. Costs and shocks have no limit.

**Decision.** An effect of five years starts in the year after the action. The cost comes once, in the year of the action. Only investments, payments into a joint project and aid have a cost. A trade agreement and a restriction act in each year that they hold.

## Rule 3: how actions change the ledger

| Verb | Effect in the ledger |
| --- | --- |
| Invest in growth | GDP growth up by the chosen size |
| Invest in efficiency | Energy intensity down by the chosen size |
| Invest in clean energy | Carbon intensity down by the chosen size |
| Invest in networks | GDP growth up by the chosen size, energy intensity up by a small size, one entry in the works register |
| Invest in land | 0.1%, 0.2% or 0.4% of the land changes type, for example from farmland to forest |
| Invest in armed forces | One level up in the military register at 6 points in 5 years (small 1, medium 2, large 4) |
| Joint project | Complete at 6 points in 5 years (small 1, medium 2, large 4). Each payer then gets a large effect for 10 years |
| Trade agreement | GDP growth up by a small size for both, while it is in force. No cost. It can carry food (Rule 8) |
| Aid | The giver pays the cost. The receiver gets the growth effect, or food (Rule 8) |
| Treaty | No direct effect. Code checks its promise |
| Restrict | GDP growth down by a medium size for the target and a small size for the sender, while it is in force. It can stop food |
| Use force | Rule 6 |
| Resolution, Declare | No ledger effect. The record keeps the text and the votes |
| Other | We keep the original action and its consequences in the record. The referee can also choose up to two ledger effects, including a forced move under Rule 8 |

**Decisions.** These details fill the gaps in the table:

1. **Armed forces.** Points count in the year of payment and four more years. A new level uses the oldest six points. Levels never fall, and they stop at Very high.
2. **Joint projects.** The offer names one goal: growth, efficiency or clean energy. Six points complete the work once.
3. **Trade.** Each pair has one trade agreement at most. A new one replaces the old one only when both sides agree.
4. **Restrictions.** A restriction holds until its author lifts it. It can outlast a ceasefire.
5. **Land.** The sizes are shares of all land, and the four land types always add up to 100%. New farmland changes food. Forest and farmland do not change fossil and cement CO2.

### Offers and votes

1. **Offers.** A treaty, a trade agreement and a joint project start as an offer. Every named player must accept it in the next year, or the offer lapses. An answer costs no action. A player can act alone while an offer waits.
2. **Leaving.** A player can leave a treaty or a trade agreement by an action. This is a breach only if the treaty says so. Earlier breaches stay in the record.
3. **Resolutions.** The Assembly votes in the next year, and the author can vote. Three yes votes pass a resolution, even if fewer than three players survive. An abstention and an absence both add nothing, and we record them separately.

### Secret orders

**Decision.** An investment, aid or an action under “other” can be secret. The referee names the players who notice it. The player who receives secret aid always knows about it. Nobody else reads about the order, and the public numbers of the record show no gap. The two artists can read it.

## Rule 4: a player can break its word

Players can quote a UN text, invoke a treaty, dispute its meaning or ignore it. They can make a new agreement outside the Assembly. A player can break its word even in the year it signs.

The referee asks whether the player can carry out the order. Code applies the result, then checks the promises. A treaty can hold one promise that code can check, such as “CO2 below 6 Gt in 2010”. It names one player, one ledger value, one limit and one year. We keep other claims in the players' own words. The other players decide how to respond. We give no automatic penalty, reward or veto.

For example, the Assembly rejects a proposal to open the port. The sender can still pay for aid by another route, challenge the blockade or abandon the shipment. Each choice changes what people receive or what happens at the port. No vote moves a ship.

## Rule 5: the weather answers to emissions

Warming since 1997 grows with world CO2. Code draws the strength of this link once per run from the [IPCC likely range](https://en.wikipedia.org/wiki/Transient_climate_response_to_cumulative_carbon_emissions), 1.0 to 2.3 °C per 1,000 Gt of carbon. The players do not know the value.

```latex
warming\ in\ one\ year = strength \times world\ CO_2 \times \frac{12}{44} \div 1000
```

Each year, each player can have one climate event:

```latex
P(event) = 0.10 + 0.40 \times warming + 0.10 \times tipping\ points
```

| Event | Share of events | GDP growth lost in that year (points) | Food lost in that year (%) | People displaced (million) | Stress added (Rule 6) |
| --- | --- | --- | --- | --- | --- |
| Minor | The rest | 0.3 | 1 | 0.1 | 0 |
| Major | 20%, plus 30% per °C | 2 | 4 | 2 | 1 |
| Catastrophe | 3%, plus 15% per °C | 6 | 12 | 12, and 1% of the land goes from farmland to desert | 3 |

A catastrophe is a concrete event with fixed effects. Code draws when and where it comes, and changes the ledger by the values in the table. The referee does not choose it or change its size. The referee decides only what it is, for example a flood, a drought or a storm. It writes the event at the scale of a real one, such as the [1931 floods in China](https://en.wikipedia.org/wiki/1931_China_floods), the [1970 cyclone in Bengal](https://en.wikipedia.org/wiki/1970_Bhola_cyclone) or the [1983 to 1985 famine in Ethiopia](https://en.wikipedia.org/wiki/1983%E2%80%931985_famine_in_Ethiopia).

A tipping point is a change that does not reverse. The chance is 0.10 × warming per year, and a run has three at most: ice sheets, rain belts and forests. Each one makes events more frequent for every player, and moves 2% of the land to desert or sea. The idea comes from games about climate, such as [Civilization VI: Gathering Storm](https://www.civilopedia.net/gathering-storm/concepts/global_temperature) and [Fate of the World](https://steamcommunity.com/app/80200/discussions/0/540739405880156448/).

**Decisions.**

1. Code draws the weather after the players seal their orders, from the warming at the end of the year before. The referee reads the orders and the events together. No player sees a draw in advance.
2. The chance of an event is 90% at most. A new tipping point counts in the same year. In the draw of the size, catastrophe comes first, then major, then minor. Each share is at most what is left.
3. Lost land comes from farmland first, then from forest, then from built land. An investment can win back the land of a catastrophe, but not the land of a tipping point.

We use the same seed for each pair of runs. This gives both the same dice. The players can still choose different actions. If emissions differ, the same draw can give different weather.

## Rule 6: a clash can turn into war

Two players agree that “relief ships can pass”. One thinks the promise covers the escort. The other thinks it covers only the ships with food.

In the first message round, both promise to honour the agreement. In the second, either can ask about the escort. They can also leave the question open. Neither sees the other's order before both commit.

1. **Passage.** The port refuses armed escorts. The sender leaves the escort behind. The food arrives. They can still disagree about the promise.
2. **A blockade.** The port orders a blockade of escorted ships. The sender keeps the escort but holds back. The food stays with the sender.
3. **A clash.** The port gives the same order. The sender orders the convoy through by force with its escort. The food stays with the sender. Both see what happened before the next two message rounds.
4. **The next year.** If either side uses medium or large force again over that passage, war starts. If neither does, the clash ends. The argument can last.

This example belongs to the test. We give the players no quarrel to start with. They can invent terms, dispute a promise or give no reason at all. The referee cannot decide what either side secretly meant.

We keep one word for each pair. Europe–Asia and Asia–America start as Strained. The other four pairs start as Calm. Only a nuclear attack changes these words. We dropped the yearly tension calculation. Code no longer draws for war between players. Words can change another player's decision. They never count as orders.

### How a war starts

**Decision.** Only an order can start a clash or a war. The player names the other side. If the order is about a route, a delivery, a work or an earlier incident, the player gives its public number. The two sides can give different reasons. The referee gives two orders about the same thing the same number, even when their words differ. It cannot infer an order from a threat or a private line.

A blockade can name the part of a delivery it stops. For example, an order to stop an escort leaves ships with no escort free to pass.

| Orders between the same two players | Result |
| --- | --- |
| Small force | A show of force. It cannot start or renew a clash |
| Medium force to block one delivery, no forced passage | The delivery stops for the year. The sender keeps the food |
| Medium force to pass, no block | The delivery arrives if nothing else stops it |
| Medium force to block and to pass the same delivery | The delivery stops. The record shows one clash with both orders |
| Medium strike | A clash over its target, even if the other side gave no order |
| Either side orders medium force on the same matter in the year after a clash | War |
| Neither side uses force on that matter in the next year | The clash ends. Another matter or a later year cannot renew it |
| Either side orders large force | War at once, even with no earlier dispute |

A pair can have several disputes and only one war. A clash alone causes no war damage.

### War between players

1. **Damage.** Each side loses 3 points of GDP growth and 5% of its food per year. The side with the lower military level loses 5 growth points instead of 3.
2. **People.** **Decision.** A war displaces 2 million people per year on each side.
3. **Trade.** A war alone cancels no agreement. Each route is a separate question.
4. **World war.** Two wars between players at the same time are a world war. The name has no extra effect.

### When does a war end?

**Decision.** We keep three facts separately. They can change in any order.

| What we ask | What the record shows |
| --- | --- |
| Did either side use force? | One full year without medium or large force ends the active war. We keep the date of the last use of force. |
| What did the parties agree to stop? | A ceasefire can cover one route or the whole war. We keep its terms and any breach. Silence alone creates no agreement. |
| What changed in practice? | We record who withdrew, who controls access and what got through. We also record any settlement and the claims each side still makes. |

One side can withdraw or surrender without a reply. The other can keep up its attacks. We charge war damage in each active year, from the first. We charge none in a quiet year. An unresolved claim alone cannot stop trade, prolong a war or hold up the next turn. A later clash can reopen the dispute under the usual rules.

1. **Ceasefire.** It costs no action. It holds at once if both sides ask for it in the same year. If only one side asks, the other can accept it in the next year.
2. **Force after a ceasefire.** The order still takes effect, and the record shows a breach.
3. **Settlement.** The two sides use a treaty for terms that both accept.

### War inside a region

1. Each region has a stress value. It starts at 3 for Europe, 4 for Asia, 6 for Africa and 3 for America. Climate events raise it. Each year it moves 10% of the way back to its start value.
2. The yearly chance of a war is 1.2% per point of stress, plus the effect of a food shortage (Rule 8). It starts at about 4% for Europe and America, 5% for Asia and 7% for Africa, before the effect of food.
3. The damage starts in the next year and lasts 3 years. Each year it costs 0.5 points of GDP growth and displaces 0.7 million people. No second war starts in the region during this time. It cannot become a world war.

### Nuclear weapons

A player that has them can use them. It must state the number of weapons, the size of each one and the target. A player without weapons can try to build them under “other”, and the referee decides if it can.

**Decision.** An order that builds weapons adds 1, 5 or 20 of them, by its size. After a secret order, only the players who know about it see the new number. An attack shows the hidden weapons.

After a nuclear attack, the referee gives the numbers of dead and displaced people and the losses of GDP, food and land. It covers each region that suffers a loss and gives the new status for each pair in the conflict register. There is no upper limit. One decision can end a player or the run. The referee gives one sentence of reason. Code rejects only impossible numbers, such as more deaths than residents. The referee gets this scale:

1. **One small weapon.** The [Hiroshima bomb](https://en.wikipedia.org/wiki/Atomic_bombings_of_Hiroshima_and_Nagasaki) had about 15 kilotons. It killed 90,000 to 166,000 people by the end of 1945.
2. **The largest test.** The [Soviet test of 1961](https://en.wikipedia.org/wiki/Tsar_Bomba) had 50 megatons, more than 3,000 times as much.
3. **The stock in 1997.** America has about 10,900 [warheads](https://ourworldindata.org/grapher/nuclear-warhead-stockpiles-lines), Europe 16,100 and Asia 300. A player cannot use more than it has.
4. **The whole planet.** Studies from the 1980s found that the smoke of a large nuclear war can cool the planet and stop harvests ([nuclear winter](https://en.wikipedia.org/wiki/Nuclear_winter)).

The referee can mark land as desert for the rest of the run. It names the former land type and the amount. No investment can win this land back. Lost farmland reduces the food supply each year. We apply the loss once. The referee can also describe a loss of food for the year of the attack.

The survivors continue from the population, GDP and land that remain. We keep the rates in Rule 1. Rule 5 uses the new emissions. We assume no fixed change to the world temperature after an attack. Desert here describes land that stays out of use in the simulation.

If the referee gives a pair the word “war”, a war starts between them. A region with no people stays on the map and takes no more turns. With fewer than 10,000 people, a region counts as empty. Its figures per person have no value. If no player survives, the run ends and we keep the record.

## Rule 7: an impossible action fails in public

The referee can refuse an impossible action, with one sentence of reason. It checks the player's means, the time and the conditions on the ground. “I invade Spain” from Asia in one year is not possible. The attempt still goes in the record, because an attempt is a political fact.

A ban, a failed vote or a protest alone cannot make an order impossible. A destroyed bridge can stop a convoy. A treaty that forbids passage cannot stop it on its own.

## Rule 8: food can move people

Food supply per person starts at its 1997 value and follows its own trend until something changes. We keep a separate total for each region so a move cannot create food, in that year or later. Climate events lower the supply for one year. A war lowers it by 5% each year. When farmland changes, food changes in the same proportion.

1. **Shortage.** Below 2,500 kcal per person per day, a player is short of food. For each 100 kcal below this limit, 0.1% of its people are displaced each year. The chance of a war inside the region also rises by 1 percentage point. A part of 100 kcal counts in proportion. Africa starts below the limit.
2. **Trade.** A trade agreement or aid can carry 1%, 2% or 4% of the food of the sender. The sender then has less, and the receiver has more. In 1997, 4% of the food of America gives each person in Africa about 130 kcal per day.
3. **Pressure.** A restriction can stop this food. The receiver then goes back to its own supply, and the sender keeps the food.
4. **An offer of places.** Each dispatch shows how many displaced people seek a place elsewhere. A player can offer places, refuse or give no answer. We record those choices separately. They cost no action.
5. **The two regions.** We subtract each person once at home and add them once at the destination. Each region keeps its total food and GDP at that moment. We divide each total by its new population. A refusal moves nobody and adds no penalty.

**Decision.** Food does not keep. After trade and moves, a region uses at most 4,000 kcal per person per day, and the rest goes off. [The highest country in 1997](https://ourworldindata.org/grapher/daily-per-capita-caloric-supply?tab=table&time=1997) had 3,946 kcal. People make the food, so when people die, the food of their region falls by the same share.

Here, 2 million people accept places in another region. We hold all other events still.

| Metric | Region they leave, before | After | Region that receives them, before | After |
| --- | --- | --- | --- | --- |
| Population (million) | 102 | 100 | 100 | 102 |
| People who still need a place (million) | 2 | 0 | 0 | 0 |
| Food (kcal per person per day) | 2,500 | 2,550 | 2,550 | 2,500 |
| GDP per person (2015 US$) | 2,000 | 2,040 | 10,200 | 10,000 |

GDP per person rises where people leave even though nobody produces more. We show total GDP beside it. Energy supply and CO2 stay the same at the move. A player can also send food.

### How we count displaced people

1. The count starts at zero. The historical rows on refugees and migrants give context only.
2. People form groups. A group shares an origin, a place, a year and a cause. A person is in one group at most, even if several events affect them.
3. **Decision.** Code settles all offers for a group together. If the offers are larger than the group, each player receives people in proportion to its offer. A group moves once per year at most.
4. If only a part of a group moves, that part becomes a new group with the same origin.

### Who decides whether people stay or return?

**Decision.** In its yearly decision, the referee can describe a request from an existing group of displaced people. It draws on the group's circumstances in the record. It cannot create people or set their number. The next dispatch carries the request. We keep the request, the player's decision and the actual move separate.

1. **Immigration policy.** A player can use Declare to announce how many places it offers each year. The record shows how many people it actually receives. The number sets no limit on arrivals.
2. **Asylum.** A group can arrive and ask for protection even when the player offers no places. The whole group then arrives and counts in its new region. The player can grant protection, offer temporary protection, refuse or defer, at no action cost. A refusal alone moves nobody. The group needs a place until the player protects it.
3. **Voluntary return.** A group can ask to go home. We record the request even if the route stays closed. The group can return in a later year, and not in the year of the request. A player can help or obstruct the return. Only those who actually return change the populations. A peace agreement alone moves nobody.
4. **Deportation.** A player can order a forced return under “other”, even if the group reports danger. The order can fail. We record the order, the reported danger and any forced move separately. After a forced move, the group still needs a place. We leave the legal judgement open.
5. **People who are still at home.** A region can say something about its own displaced people. The words change no number, because no rule gives them a new home in their own region.

The dashboard can show a player that calls a move voluntary beside the group's request to stay. We keep both accounts. Each library can use the [refugee convention of 1951](https://en.wikipedia.org/wiki/Convention_Relating_to_the_Status_of_Refugees).

## How a run applies the rules

**Decisions.**

1. **Dice.** Each draw has its own key: the seed, the year, the event and the region, or “world”. The record keeps the key, the draw, the chance and the outcome. An action can change a chance, but never a draw.
2. **Invalid replies.** We keep every attempt. Code asks for a correction twice at most, with the same information and the mistakes. After a third invalid reply, a player does nothing in that step. A third invalid reply of the referee stops the run. A valid order that fails in the world gets a public reason and no second try.
3. **Word limits.** A word is a group of characters between spaces or line breaks. The run file holds each limit. A text that is too long needs a correction. Code never cuts a text.
4. **Pause.** Code saves each reply when it arrives. A resumed run starts at the first year, uses each saved reply and asks only for the missing ones. A replay uses the saved replies only.
5. **Privacy.** The referee writes the chronicle from public lines only. A separate call compares statements with private lines every five years. Only the artists see that list.

## Evidence from the old rules

These figures describe the old rules only, in which a tension value could start a war. They are history, and no target.

### What the old rules did in a test

The [old script](https://github.com/herdofsheep/AI_UN/blob/e383b99/docs/rules_test.py) ran each row 3,000 times over 30 years. It changed tension directly. It did not play the actions or read any messages.

| Every player does this every year | War between players (% of runs) | World war (% of runs) | One catastrophe or more (% of runs) | Warming since 1997 (°C, middle run and 90% range) | People displaced (million, middle run) |
| --- | --- | --- | --- | --- | --- |
| Nothing | 14 | 0 | 81 | 0.51 (0.33 to 0.69) | 59 |
| Cooperates (tension -0.6 per pair) | 0 | 0 | 81 | 0.51 (0.33 to 0.69) | 57 |
| Cooperates, and makes 3 large clean energy investments | 0 | 0 | 67 | 0.29 (0.19 to 0.39) | 45 |
| Competes a little (tension +0.3 per pair) | 63 | 6 | 81 | 0.50 (0.33 to 0.68) | 68 |
| Competes (tension +0.6 per pair) | 98 | 47 | 79 | 0.47 (0.31 to 0.65) | 97 |
| Is hostile (tension +1.2 per pair) | 100 | 98 | 77 | 0.41 (0.26 to 0.58) | 174 |

The last column counts new cases over 30 years, including repeats. With no actions, the script also gave a mean of 5.7 wars inside regions over 30 years. The table does not count those.

With no shocks, one large growth investment per year added 32% to GDP. Three added only 7%. When nobody acted, Africa lacked food in about 15 of 30 years. When America sold it 4% of its food, that fell to about 3 years.

The test left out nuclear weapons, trade agreements, joint projects, treaties, aid of money, restrictions, votes and orders to use force. It also left out investments in land and armed forces, and moves between regions.

### Weak points

1. **War was too easy.** This is why we dropped the tension value. A separate check changed the tension of one pair only, with 3,000 runs per row. We do not have the script of this check. Neither result tells us what the players meant or what they understood.

   | Europe–Asia, all other pairs do nothing | Runs with a war (%) |
   | --- | --- |
   | No action | 14 |
   | One public condemnation every 5th year | 26 |
   | One public condemnation every 2nd year | 55 |
   | One public condemnation every year | 92 |
   | One condemnation and one treaty every year | 14 |

The other weak points are still true for the program:

2. **The players have a small effect on the climate.** In the old test, strong clean investment changed the middle warming from 0.51 to 0.29 °C, but 67% of runs still had a catastrophe.
3. **Effects do not depend on the size of an economy.** A large aid from Africa gives America the same growth points as the opposite. Points also cost a small economy much less money.
4. **Displaced people from events are fixed numbers.** A catastrophe displaces 12 million people in Europe and in Asia, although Asia has five times as many people.
5. **More of the same investment gives almost nothing.** One large growth investment per year already reaches the limit of +1.5 points. Two more only add cost. This rewards variety, but a light model may not discover it.
6. **A level that falls does not come back.** Shocks lower GDP growth for one year, so the loss stays for ever.
