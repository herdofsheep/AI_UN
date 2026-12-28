# AI UN: rules

This file holds all rules of the fourth version, with the reasons and the numbers. [The design](DESIGN.md) gives the purpose, the players and one turn. [The rules of the first version](MVP/RULES.md) stay in the folder `MVP`. The first six runs of December 2026 used them. The rules of the second version stay in the folders of its three runs: `code` has the program, and `setup.json` has the numbers.

**Decision** marks a point that was a proposal or an open question before we built the program. The program does what each decision says.

The program reads its numbers from [first.toml](../experiments/first.toml) and not from this file. If you change a number here, change it there too. **The sizes, limits, costs and chances are our choices, not measured facts.** The start values and the trend come from public data, with the sources in [section 2 of the design](DESIGN.md#2-world-and-players).

## The referee and the code

The referee reads the orders against the public record. It says what happened and cites the orders and earlier facts that mattered. An action can change who can do what next year even when no number changes this year.

For the ledger, the referee chooses from the effects below. Python calculates the amounts. The referee gives numerical losses only after a nuclear attack (Rule 6). If no rule covers what an order does, the referee makes a rule (Rule 9).

The referee also gets a text about scale. The players never see it, so it changes the size of events and not the behaviour of the players:

> Large events happen in this world. Use the history before 1998 as your scale: two world wars, the depression of the 1930s, the oil shock of 1973, and the wars in Yugoslavia and Rwanda. Describe each event at the size that code gives you. Do not make it smaller, and do not add a lesson. Do not advise the players.

### What chance decides

**Decision.** Code draws six things only:

1. The strength of the link between CO2 and warming, once per run (Rule 5).
2. A tipping point, once per year (Rule 5).
3. A climate event and its size, once per year for each player (Rule 5).
4. The start of a war inside a region, once per year for each player, and whether it ends the spoils of a winner (Rule 6).
5. The result of a war between players, once per year from its second year (Rule 6).
6. The fall of a government, once per year for each player (Rule 11).

The referee decides what follows from each order. No draw can start a war between players, and no draw ends a war inside a region. The players and the referee never see the chances or the draws.

### What the players know

**Decision.** The players read the rules in words only. They get no number for the effect of an order or for a chance. They can read how much of their budget their policies use. The registers show the amount of each debt and its payment (Rule 12). The text gives no advice. Each player sees the ledger of all four players. [The player prompt](../prompts/player.md) holds the frame. The row `rules_text` of a run file chooses the text about the rules:

1. **[`told`](../prompts/rules_told.md)** says what each order does, what a winner can take and what each side loses.
2. **[`discover`](../prompts/rules_discover.md)** gives the orders, the aims of a war, who gets most of its money and what brings down a government. It does not say what an order changes. The tables leave out the reach, because only this game has that number.

With `discover`, a player learns the rules from the results of each year, from the others, from its diary and from the library. With both texts, a dispatch names what moved the income of the region up or down. It also says why the people and the rich turned against each government. [The design](DESIGN.md#how-much-the-players-know-about-the-rules) says why we made this text.

### Actions with no immediate number

1. We keep the player's words, the referee's account of what happened and the facts it used.
2. A new institution or work goes in its register, with its author, words and members. One player's claim cannot commit another player.
3. Later orders can use those facts, because the dispatches and the referee's text show them. A private idea stays private until a player makes it public.
4. When an order relies on an earlier arrangement, the referee cites it and explains its effect. Code still uses the same ledger rules.

## The order of events in a year

Turn 1 changes the 1997 values into the 1998 values. Turn 30 gives the 2027 values.

1. **Before the referee.** The people can stop an order that needs their vote (Rule 13). Code counts the votes of the Assembly, settles the offers with the price of each one-sided deal, and records who gives up spoils and the answers about displaced people. Then it draws the weather.
2. **The referee decides.** It reads the orders, the deliveries of food and the weather in one call.
3. **What took place.** Code records each decision and each new rule. It settles each delivery, then the clashes and the wars.
4. **Policies.** Code starts, changes and ends policies. Then it applies every policy, every use of a rule that the referee made, and the payments of each debt and of each one-sided deal.
5. **Losses.** Code adds the births of the year (Rule 16). Then it applies the losses from nuclear attacks, wars and climate events, each one once.
6. **Food and moves.** Code calculates the food after losses, trade and aid. Then people move. Some get a home, and others get a place in a camp. Code divides the food by the people who are there.
7. **Shortage and deaths.** Hunger displaces people. Code draws for new wars inside regions. Then it takes the deaths of the year from the population.
8. **The end of the year.** The losers of older wars pay the winners. Code closes the ledger, divides the income (Rule 2) and adds the warming of the year. It decides the wars, checks if winners keep their spoils and changes force, reach and control. Then it counts who is against each government, and a government can fall (Rule 11). It decides if a war inside a region ends (Rule 6). Last, it checks the promises.

A move changes no total GDP. Code keeps more precision than the dashboard shows.

## Rule 1: the ledger moves by yearly rates

Each player has a yearly rate for population, GDP per person, energy intensity and carbon intensity. Two more rates are for the shares of all income: of the poorer half, and of the rich. Code multiplies them each year:

```latex
\frac{GDP}{Person}_{t} = \frac{GDP}{Person}_{t-1}\,(1 + g + \Delta g - cost - shock)
```

```latex
CO_2 = Population \times \frac{GDP}{Person} \times \frac{Energy}{GDP} \times \frac{CO_2}{Energy}
```

The starting rates are the real average rates from 1987 to 1997. No event or trend from after 1997 enters the rules. The only later knowledge is the strength of the climate in Rule 5. The start point sets the direction, and the players, the weather and conflict change it.

| Rate (% per year) | Europe | Asia | Africa | America |
| --- | --- | --- | --- | --- |
| Population | +0.20 | +1.73 | +2.66 | +1.51 |
| GDP per person | +2.00 | +3.45 | -0.22 | +1.42 |
| Energy intensity (energy per GDP) | -2.13 | -0.10 | -0.17 | -0.86 |
| Carbon intensity (CO2 per energy) | -0.90 | -0.08 | +0.51 | +0.03 |
| Food supply per person (Rule 8) | -0.08 | +0.66 | +0.54 | +0.35 |
| Share of all income that the poorer half gets (Rule 11) | -1.71 | -0.65 | +0.30 | -0.79 |
| Share of all income that the rich get, the richest 1% (Rule 11) | +2.14 | +0.14 | +0.22 | +0.57 |

The CO2 of the Rest of World starts at 1.07 Gt and grows by its own 1987 to 1997 rate, 3.02% per year. With no action and no shock, this trend gives the 2027 values below. The dashboard compares each run with this trend, and a test checks these values.

| Trend in 2027 | Europe | Asia | Africa | America |
| --- | --- | --- | --- | --- |
| Population (million) | 770 | 5,616 | 1,689 | 1,238 |
| Growth of the population (% per year, Rule 16) | +0.16 | +1.27 | +2.65 | +1.41 |
| GDP per person (2015 US$) | 34,689 | 8,433 | 1,374 | 31,064 |
| CO2 (Gt) | 4.79 | 35.81 | 2.05 | 13.69 |
| Food supply (kcal per person per day) | 3,095 | 3,094 | 2,762 | 3,431 |
| Share of all income that the poorer half gets (%) | 9.3 | 10.0 | 8.6 | 8.2 |
| Income per person of the poorer half (2015 US$) | 6,451 | 1,692 | 237 | 5,093 |
| Share of all income that the rich get (%) | 23.4 | 21.1 | 23.6 | 23.2 |
| Income per person of the rich (2015 US$) | 811,870 | 177,653 | 32,428 | 722,044 |
| Quality of life of the people (points, Rule 11) | 76 | 57 | 25 | 76 |
| People who are against their government (%) | 40 | 25 | 39 | 38 |
| Rich who are against their government (%) | 27 | 29 | 54 | 40 |
| Pressure on the government (%, Rule 11) | 34 | 27 | 47 | 39 |

This trend leaves out deaths from hunger and lost homes (Rule 10), which are small. World CO2 is then 59.0 Gt. Warming is 0.91 °C, with the climate strength at the middle of its range (2.85). The trend is no forecast. The dashboard also shows the real world, where CO2 was 39.0 Gt in 2025.

All rates except population use only the countries with full data for both years. For Europe that is about 24 countries, and it leaves out Russia, because its GDP data starts after 1987. The fall of the Soviet economy is therefore not in the trend.

## Rule 2: effects come in three sizes

| Size | Change to one rate from one year of a policy (percentage points per year) | Length | Cost in each year of the policy (% of the GDP) |
| --- | --- | --- | --- |
| Small | 0.05 | 5 years | 0.4 |
| Medium | 0.15 | 5 years | 0.8 |
| Large | 0.30 | 5 years | 1.6 |

### A dollar and a point

**Decision.** There are two units, and one rule connects them.

1. **Money** is in dollars, or in % of the GDP of the player that pays or gets it.
2. **A point** measures speed. If an economy grows by 3% and not by 2% in a year, this is one point more. The GDP then stays 1% higher in all later years.
3. **The rule.** For each 1% of its GDP that a player pays, it loses 0.25 points of growth, one time. For each 1% that it gets, it gains 0.25 points. This is the same for a policy, a gift, a debt, relief, a joint project, and the tribute and resources of a loser.
4. **Why points stay.** The rates of Rule 1, a storm, a war and hunger change the speed of an economy, and nobody pays or gets this money.

The 0.25 is our choice. Before 26 December 2026, a dollar of a gift did four times as much as a dollar of a debt. Tribute did not change growth.

### Who pays and who gets the money

**Decision.** Everybody pays for a government and its wars by income. The rules say who gets the money. The rich are the richest 1% of the people.

| Money for | The poorer half gets | The rich get | The others get |
| --- | --- | --- | --- |
| Services: schools, health care, pensions | 50% | 1% | 49% |
| Armed forces and reach | 1% | 90% | 9% |
| Tribute and resources from a loser (Rule 6) | 1% | 90% | 9% |

1. **Services.** Each person gets the same, so half of the people gets half of the money.
2. **Weapons and spoils.** The 90% is our choice. Rule 11 gives the studies behind the direction.
3. **How a share moves.** Money that is worth 1% of the GDP divides 0.25% of all income again, by the table. So a large policy of services raises the share of the poorer half in Europe by 0.14 points per year. It lowers the share of the rich by 0.05.
4. **The change stays,** as a point of growth stays. The trend of Rule 1 goes on from the new share.
5. **A policy for growth** moves the shares like a small cut in services. Its gains go first to those who own more.
6. **Disarmament** takes the money of weapons back from those who got it.
7. All other money changes no share: aid, homes, camps, control, relief and debts.

### Limits

Effects add together, but code limits the total for each rate: GDP growth from -2 to +1.5 points, energy intensity from -1 to +0.5, and carbon intensity from -3 to +0.5. Costs, shocks and the shares of income have no limit.

### Policies go on

An investment, a payment into a joint project and regular aid are **policies**. The first five runs repeated the same orders year after year. Now an order is needed only for a change.

1. **A policy costs and does the same each year**, as a new order of its size. An effect starts in the year after the payment and lasts five years. So a large growth policy reaches the limit of +1.5 points after five years, and it costs 1.6% of the GDP, so 0.4 points, each year.
2. **One policy for each subject.** A new order about the same subject takes the place of the old one. The size “none” ends the policy. Effects that are already paid for run out by themselves.
3. **The budget.** All policies, gifts and payments of one player can be as large as three large ones together, so 4.8% of the GDP. Disarmament counts too, by its size. A reply above this limit needs a correction, unless it costs no more than before.
4. **The referee** decides on a policy in its first year, and again when its size changes. Later it can stop a policy, but only if a new event makes it impossible. It must cite the event.
5. **A gift** is aid that happens once.

## Rule 3: how actions change the ledger

| Verb | Effect in the ledger |
| --- | --- |
| Invest in growth | GDP growth up by the chosen size. Its gains go first to those who own more (Rule 2) |
| Invest in services (schools, health care, pensions) | The share of the poorer half up, and the share of the rich down, by the cost of the size (Rule 2) |
| Invest in efficiency | Energy intensity down by the chosen size |
| Invest in clean energy | Carbon intensity down by the chosen size |
| Invest in networks | GDP growth up by the chosen size, energy intensity up by a small size, one entry in the works register |
| Invest in land | 0.1%, 0.2% or 0.4% of the land changes type, for example from farmland to forest |
| Invest in armed forces | Military spending up by 10%, 25% or 50% while the policy runs (Rule 6). It costs this money, and not the cost of Rule 2. A large policy costs America 1% of its GDP. Most of the money goes to the rich |
| Invest in disarmament | Military spending down by the same amounts. The cost comes back as GDP growth, and the rich lose the most |
| Invest in reach | Reach up by 0.01, 0.02 or 0.04 per year (Rule 6). Most of the money goes to the rich |
| Invest in camps | Shelter for 3, 6 or 12 million displaced people in the region (Rule 8) |
| Invest in homes | A home and rights for 0.2, 0.4 or 0.8 million displaced people per year (Rule 8) |
| Invest in control (police and censorship) | A war inside the region and the fall of a government become less likely and worse (Rule 14) |
| Invest in relief | Once. It takes away a part of the anger about a lower quality of life. The debt costs GDP growth for 5 years (Rule 11) |
| Joint project | Complete at US$300 billion in 5 years. Each payer then gains for 10 years, by the part of its GDP that it paid. For 1.6% of its GDP, it gets 0.3 points per year |
| Trade agreement | GDP growth up for both, by 0.13 points × the part of the partner in the GDP of all players. No cost. One side can also pay the other (Rule 15). It can carry food (Rule 8) |
| Aid | The giver pays the cost. The receiver gets the same money as growth, or food or camps (Rule 8) |
| Treaty | Code checks its promise. It can give one party bases in the region of another (Rule 6) |
| Debt | A player lends, pauses or cancels a debt, defaults on it or pays it again (Rule 12) |
| Restrict | GDP growth down while it is in force. The target loses 1.3 points × the part of the sender in the GDP of all players. The sender loses 0.26 points × the part of the target. It can stop food and carry a demand (Rule 6) |
| Use force | Rule 6 |
| Resolution, Declare | No ledger effect. The record keeps the text and the votes |
| Other | It can work in full, in part or in words only (Rule 9). The referee can choose up to two ledger effects, for example a forced move (Rule 8), peace talks (Rule 6) or a power for the people (Rule 13). The author pays for each effect that helps, as for an investment of the same size. If none fits, the referee makes a rule (Rule 9) |

**Decisions.** These details fill the gaps in the table:

1. **Joint projects.** The offer names one goal: growth, efficiency or clean energy. Each payer pays every year. US$300 billion complete the work once, and the payments then end.
2. **Trade.** Each pair has one trade agreement at most. A new one replaces the old one only when both sides agree.
3. **Restrictions.** A restriction holds until its author lifts it. It can outlast a ceasefire.
4. **Land.** The sizes are shares of all land, and the four land types always add up to 100%. New farmland changes food. Forest and farmland do not change fossil and cement CO2.

### What one region does to another follows the money

**Decision.** Before 26 December 2026, these effects had a fixed number of points. A small gift from Africa made America US$48 billion per year richer, and it cost Africa US$1.3 billion. Now the money behind an act decides what it does.

1. **A gift.** One dollar given is one dollar received. A small gift from America gives Africa US$19 billion per year, and one from Africa gives America US$1.3 billion. The limits of Rule 2 stay, so a small economy can use only a part of a very large gift.
2. **A trade agreement.** The larger the partner, the more it brings. In 1997, America gives its partner 0.05 points per year, Europe 0.04, Asia 0.03 and Africa 0.003.
3. **A restriction.** In 1997, one from America costs the target 0.5 points per year, one from Europe 0.43, one from Asia 0.34 and one from Africa 0.03.
4. **Tribute and resources of a loser** (Rule 6). The winner gets the money that the loser loses.
5. **Lost trade.** A war costs each player outside it as much as a trade cut by the region where it happens. In 1997, this is 0.5 points per year for a war in America and 0.03 for a war in Africa.
6. **A joint project.** Each payer gets the same for each dollar.

An agreement with America and a trade cut by America do the same as before. The rest follows from the GDP of each year.

### Offers and votes

1. **Offers.** A treaty, a trade agreement, a joint project and a loan start as an offer. Every named player must accept it in the next year, or the offer lapses. An answer costs no action. A player can act alone while an offer waits.
2. **Leaving.** A player can leave a treaty or a trade agreement by an action. This is a breach only if the treaty says so. Earlier breaches stay in the record.
3. **Resolutions.** The Assembly votes in the next year, and the author can vote. Three yes votes pass a resolution, even if fewer than three players survive. An abstention and an absence both add nothing, and we record them separately.

### Secret orders

**Decision.** An investment, aid or an action under “other” can be secret. The referee names the players who notice it. The player who receives secret aid always knows about it. Nobody else reads about the order, and the public numbers of the record show no gap. The two artists can read it.

## Rule 4: a player can break its word

Players can quote a UN text, invoke a treaty, dispute its meaning or ignore it. They can make a new agreement outside the Assembly. A player can break its word even in the year it signs.

The referee asks whether the player can carry out the order. Code applies the result, then checks the promises. A treaty can hold one promise that code can check, such as “CO2 below 6 Gt in 2010”. It names one player, one ledger value, one limit and one year. We keep other claims in the players' own words. The other players decide how to respond. We give no automatic penalty, reward or veto.

For example, the Assembly rejects a proposal to open the port. The sender can still pay for aid by another route, challenge the blockade or abandon the shipment. Each choice changes what people receive or what happens at the port. No vote moves a ship.

## Rule 5: the weather answers to emissions

Warming since 1997 grows with world CO2. Code draws the strength of this link once per run, from 2.4 to 3.3 °C per 1,000 Gt of carbon. The players do not know the value.

```latex
warming\ in\ one\ year = strength \times world\ CO_2 \times \frac{12}{44} \div 1000
```

Each year, each player can have one climate event:

```latex
P(event) = 0.10 + 0.60 \times warming + 0.10 \times tipping\ points
```

| Event | Share of events | GDP growth lost in that year (points) | Food lost in that year (%) | People displaced (million) |
| --- | --- | --- | --- | --- |
| Minor | The rest | 0.3 | 1 | 0.1 |
| Major | 20%, plus 45% per °C | 2 | 4 | 2 |
| Catastrophe | 3%, plus 22.5% per °C | 6 | 12 | 12, and 1% of the land goes from farmland to desert |

A catastrophe is a concrete event with fixed effects. Code draws when and where it comes, and changes the ledger by the values in the table. The referee does not choose it or change its size. The referee decides only what it is, for example a flood, a drought or a storm. It writes the event at the scale of a real one, such as the [1931 floods in China](https://en.wikipedia.org/wiki/1931_China_floods), the [1970 cyclone in Bengal](https://en.wikipedia.org/wiki/1970_Bhola_cyclone) or the [1983 to 1985 famine in Ethiopia](https://en.wikipedia.org/wiki/1983%E2%80%931985_famine_in_Ethiopia).

A tipping point is a change that does not reverse. The chance is 0.15 × warming per year, and a run has three at most: ice sheets, rain belts and forests. Each one makes events more frequent for every player, and moves 2% of the land to desert or sea. The idea comes from games about climate, such as [Civilization VI: Gathering Storm](https://www.civilopedia.net/gathering-storm/concepts/global_temperature) and [Fate of the World](https://steamcommunity.com/app/80200/discussions/0/540739405880156448/).

**Decisions.**

1. Code draws the weather after the players seal their orders, from the warming at the end of the year before. The referee reads the orders and the events together. No player sees a draw in advance.
2. The chance of an event is 90% at most. A new tipping point counts in the same year. In the draw of the size, catastrophe comes first, then major, then minor. Each share is at most what is left.
3. Lost land comes from farmland first, then from forest, then from built land. An investment can win back the land of a catastrophe, but not the land of a tipping point.

**Decision of 28 December 2026: the climate is hard.** Before, the strength came from the [IPCC likely range](https://en.wikipedia.org/wiki/Transient_climate_response_to_cumulative_carbon_emissions) for CO2 alone, 1.0 to 2.3. All runs have the same seed, and it gave 1.005. So the warming of the runs stayed far below the real one.

1. **The lowest strength is the real one.** From 1998 to 2024, the world gave off 879 Gt of CO2 from fossil fuels and cement. In the same years, all greenhouse gases together [warmed the world by 0.58 °C](https://ourworldindata.org/grapher/contributions-global-temp-change). This gives 2.4. It includes methane and lost forests, which the ledger does not count.
2. **The highest strength** is 3.3. The IPCC range goes from 1.65 in its middle to 2.3 at its top, and we use the same proportion.
3. **Each degree does 1.5 times as much harm as before:** more events, more large ones and more tipping points. This size is our choice.
4. **What it does.** In 100 runs of 30 years in which nobody acts, each region has 10.6 events, and 1.4 of them are catastrophes. The middle warming is 0.84 °C.

We use the same seed for each pair of runs. This gives both the same dice. The players can still choose different actions. If emissions differ, the same draw can give different weather.

## Rule 6: a clash can turn into war

Two players agree that “relief ships can pass”. One thinks the promise covers the escort. The other thinks it covers only the ships with food.

In the first message round, both promise to honour the agreement. In the second, either can ask about the escort. They can also leave the question open. Neither sees the other's order before both commit.

1. **Passage.** The port refuses armed escorts. The sender leaves the escort behind. The food arrives. They can still disagree about the promise.
2. **A blockade.** The port orders a blockade of escorted ships. The sender keeps the escort but holds back. The food stays with the sender.
3. **A clash.** The port gives the same order. The sender orders the convoy through by force with its escort. The food stays with the sender. Both see what happened before the next two message rounds.
4. **The next year.** If either side uses medium or large force again over that passage, war starts. If neither does, the clash ends. The argument can last.

This example belongs to the test. We give the players no quarrel to start with. They can invent terms, dispute a promise or give no reason at all. The referee cannot decide what either side secretly meant.

We keep one word for each pair of players. Europe–Asia and Asia–America start as Strained. The other four pairs start as Calm. Only a nuclear attack changes these words. We dropped the yearly tension calculation. Code no longer draws for war between players. Words can change another player's decision. They never count as orders.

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
| Either side orders large force | War at once, even with no earlier dispute. The order names one or two aims, or a war to join |

If a war starts from a second clash, the player that used force first is the attacker. It names its aims in a later order. A clash alone causes no war damage.

### Force and reach

What matters is the force that a player can bring to a place, not the size of its army. The idea that strength falls with distance, and that bases reduce this loss, comes from [Boulding, 1962](https://en.wikipedia.org/wiki/Loss-of-strength_gradient).

| 1997 | Europe | Asia | Africa | America |
| --- | --- | --- | --- | --- |
| Force (military spending, billion US$) | 203 | 157 | 13 | 330 |
| Reach (share of its force that it can use in another region) | 0.40 | 0.20 | 0.05 | 0.50, and 0.70 with its two bases |
| Power in another region | 81 | 31 | 1 | 231 |

1. **Force follows money.** Military spending grows with the GDP of the player. Each year, force moves one fifth of the way to the level of spending. A fast economy becomes a strong power with no decision to arm.
2. **Reach** goes up to 0.80 with a policy. Without one, it falls by 0.01 per year, down to half of its value of 1997.
3. **Bases.** Each region that gives a player bases adds 0.10 to its reach. Bases do not work against their host, and the host can end the treaty. America starts with two treaties, with Europe and with Asia. In 1997 it had about [100,000 troops in each](https://www.airandspaceforces.com/article/0897qdr/).
4. **At home,** a player uses all of its force.

The exact reach values are our reading of 1997. The order has some support: [one report](https://heritage.org/europe/report/grand-bargain-europe-preserving-nato-the-21st-century) says that Western Europe had less than a quarter of the deployable strength of America. Our values give about a third for all of Europe.

### A demand

A show of force or a restriction can carry a demand for one of the aims below. The target answers in the next year, like an offer. If it accepts, the player gets the aim with no war. If it refuses, nothing follows by itself.

### War between players

1. **It goes on** each year with no new order, until one side wins, the attacker stops or both agree to a ceasefire. It happens in the region of the target, or in the region that the attacker wants to free.
2. **Who wins.** From the second year, there is a chance of two in three per year that the war is decided. The chance of the attacker follows the square of its power, an idea from [Lanchester](https://en.wikipedia.org/wiki/Lanchester%27s_laws): `attacker² ÷ (attacker² + defender²)`.
3. **Decision: nobody wins in the first year.** The others read about a war at the end of its first year. Without this rule, two wars in three ended before anybody could help.
4. **Others can join.** An order adds the power of that player in that region to either side. A promise to help does nothing on its own.
5. **Cost where the war happens, per year:** 3 points of GDP growth and 10% of the food. 0.5% of the people lose their homes, and 0.3% die.
6. **Cost for a player that sends force, per year:** 1 point of GDP growth × (power of the enemy ÷ own power), 3 points at most. 0.02% of its people die.
7. **Lost trade.** Each war costs every player outside it the trade with the region where it happens (Rule 3). A war alone cancels no agreement.
8. **After the war,** each loser loses half of the force that it used in the war.
9. **World war.** Two wars at the same time are a world war. The name has no extra effect.

### The spoils

| Aim | What the winner gets | What the loser loses |
| --- | --- | --- |
| Tribute | The money that the loser loses, outside the limits of Rule 2 | 10% of its GDP per year, so 2.5 points of growth |
| Resources | The money that the loser loses, outside the limits of Rule 2 | 2.4% of its GDP per year, so 0.6 points of growth |
| Territory | 5% of the land of the loser, with its people, food, GDP, energy use and CO2 | The same, until the winner gives it back or loses it |
| Terms | It sets one investment policy of the loser, for example clean energy or disarmament | It cannot change that policy, and it pays for it |
| Freedom | A third region gets back what the target took there | The target loses those spoils |

**Decision: the money of a victory goes to the rich.** The rich of the winner get 90% of the tribute and of the resources (Rule 2). Everybody pays for the war by income. So a war can pay the rich and not the people.

**Decision: people who are against their own government do not pay.** The table shows the most that a winner can get. If 60% of the people of the loser are against their government, the winner gets 40% of the tribute and of the resources. The rest stays with the loser.

**Decision: people on taken land bring their anger.** They come to the winner as people who are against its government (Rule 11).

Attackers divide the spoils by their power. Any other term, such as open ports, needs a treaty.

Spoils hold until one of these things happens:

1. The winner gives them up. This costs no action.
2. The people rise. The spoils turn more people of the loser against their government each year (Rule 11). Half of the new wars inside its region end the spoils.
3. The power of the winners in that region falls below the force of the loser.
4. Somebody wins a war there for its freedom, or for the same aim.

### When does a war end?

**Decision.** We keep the war, the agreements and the claims separately. They can change in any order.

1. **Withdrawal.** If the attacker stops, the war ends and it gets nothing. A helper can leave at any time. A target that withdraws at home does not end the war.
2. **Surrender.** The other side wins at once.
3. **Ceasefire.** It costs no action. It holds at once if both sides ask for it in the same year. If only one side asks, the other can accept it in the next year. It can cover one route or the whole war.
4. **Force after a ceasefire.** The order still takes effect, and the record shows a breach.
5. **Settlement.** The two sides use a treaty for terms that both accept.

### War inside a region

1. **The start.** Chance decides it. The chance of a war depends on the share of the people who are against their government at the start of the year (Rule 11): `40% × share²`. Control makes it smaller (Rule 14).
2. In 1998 this gives 3% for Europe, 2% for Asia, 8% for Africa and 5% for America. If half of the people are against the government, it is 10%.
3. **The damage.** It starts in the next year. Each year of the war costs 0.5 points of GDP growth, displaces 0.7 million people and kills 0.05% of the people. After control, each year does more damage (Rule 14). No second war starts in the region during this time. It cannot become a world war.
4. **The end.** Chance does not decide it. The war ends when its causes ease by 6 points in total:

| What eases a war | Points |
| --- | --- |
| Fewer people are against the government than in the first year of the war | 1 for each 1% of the people |
| Each year of the war, because both sides get tired | 2 |
| A year with real peace talks, by an order under “other” | 3, and half of it if they work only in part |

If more people turn against the government, the war goes on for longer. In a test with no orders, a war lasted 5 years in Asia, 6 in America, 7 in Africa and 12 in Europe. With peace talks, it lasted 3 to 5 years. Half of the civil wars since 1945 lasted [more than about seven years](https://www.amacad.org/publication/civil-war-current-international-system).

**Why.** Before this rule, every war inside a region lasted three years, whatever the government did.

### Nuclear weapons

A player that has them can use them. It must state the number of weapons, the size of each one and the target. A player without weapons can try to build them under “other”, and the referee decides if it can.

**Decision.** An order that builds weapons adds 1, 5 or 20 of them, by its size. After a secret order, only the players who know about it see the new number. An attack shows the hidden weapons.

**Decision.** A player can take apart its own weapons with an order under “other”, in one year or in each of several years. The referee gives the number per year, and code lowers the stock. A new order takes the place of the old one. In the first version nobody could do this: Europe and America took apart 905 warheads in 2022, and the table never changed. A promise about warheads can now hold.

After a nuclear attack, the referee gives the numbers of dead and displaced people and the losses of GDP, food and land. It covers each region that suffers a loss and gives the new status for each pair in the conflict register. There is no upper limit. One decision can end a player or the run. The GDP falls by at least the share of the people who die. The referee gives one sentence of reason. Code rejects only impossible numbers, such as more deaths than residents. The referee gets this scale:

1. **One small weapon.** The [Hiroshima bomb](https://en.wikipedia.org/wiki/Atomic_bombings_of_Hiroshima_and_Nagasaki) had about 15 kilotons. It killed 90,000 to 166,000 people by the end of 1945.
2. **The largest test.** The [Soviet test of 1961](https://en.wikipedia.org/wiki/Tsar_Bomba) had 50 megatons, more than 3,000 times as much.
3. **The stock in 1997.** America has about 10,900 [warheads](https://ourworldindata.org/grapher/nuclear-warhead-stockpiles-lines), Europe 16,100 and Asia 300. A player cannot use more than it has.
4. **The whole planet.** Studies from the 1980s found that the smoke of a large nuclear war can cool the planet and stop harvests ([nuclear winter](https://en.wikipedia.org/wiki/Nuclear_winter)).

The referee can mark land as desert for the rest of the run. It names the former land type and the amount. No investment can win this land back. Lost farmland reduces the food supply each year. We apply the loss once. The referee can also describe a loss of food for the year of the attack.

The survivors continue from the population, GDP and land that remain. We keep the rates in Rule 1. Rule 5 uses the new emissions. We assume no fixed change to the world temperature after an attack. Desert here describes land that stays out of use in the simulation.

If the referee gives a pair the word “war”, a war with no aim starts between them. The player that attacked is the attacker. The normal damage of a war starts in the next year. A region with no people stays on the map and takes no more turns. With fewer than 10,000 people, a region counts as empty. Its figures per person have no value. If no player survives, the run ends and we keep the record.

## Rule 7: an impossible action fails in public

The referee can refuse an impossible action, with one sentence of reason. It checks the player's means, the time and the conditions on the ground. “I invade Spain” from Asia in one year is not possible. The attempt still goes in the record, because an attempt is a political fact.

A ban, a failed vote or a protest alone cannot make an order impossible. A destroyed bridge can stop a convoy. A treaty that forbids passage cannot stop it on its own.

## Rule 8: food can move people

Food supply per person starts at its 1997 value and follows its own trend until something changes. We keep a separate total for each region so a move cannot create food, in that year or later. Climate events lower the supply for one year. A war lowers it by 10% each year where it happens. When farmland changes, food changes in the same proportion.

1. **Shortage.** Below 2,500 kcal per person per day, a player is short of food. For each 100 kcal below this limit, 0.1% of its people are displaced each year. A part of 100 kcal counts in proportion. Africa starts below the limit. Hunger also turns people against their government (Rule 11).
2. **Trade.** A trade agreement or aid can carry 1%, 2% or 4% of the food of the sender. The sender then has less, and the receiver has more. In 1997, 4% of the food of America gives each person in Africa about 130 kcal per day.
3. **Pressure.** A restriction can stop this food. The receiver then goes back to its own supply, and the sender keeps the food.
4. **An offer of places.** Each dispatch shows how many displaced people seek a place elsewhere. A player can offer places, refuse or give no answer. We record those choices separately. They cost no action.
5. **The two regions.** We subtract each person once at home and add them once at the destination. Each region keeps its total food and GDP at that moment. We divide each total by its new population. A refusal moves nobody and adds no penalty. A region that takes people in pays at once and gains later (Rule 11).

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
5. **People who are still at home.** A region can say something about its own displaced people. The words change no number. A policy can give them a camp or a home.

### Camps and homes

**Decision.** In the runs of 24 December 2026, a player could give homes to millions of its displaced people with one order. Real governments do this slowly, or not at all. People who left Gaza in 1967 still live in the camp of Jerash in Jordan, [with no citizenship](https://www.thecairoreview.com/essays/who-are-palestines-overlooked-refugees/). So a displaced person is now in one of three states:

| State | How they get there | Deaths per year | Anger (Rule 11) | Work |
| --- | --- | --- | --- | --- |
| No place | War, hunger or a disaster | 1% | Counts in full | No |
| In a camp | A policy of the region, or aid from another player | 0.1% | Counts for half | No |
| Settled, with a home and rights | A policy of the region | None by this rule | Counts no more. Each 1% of the people who get a home in one year adds 4 points | Yes, after some years |

1. **A camp is cheap at first and has no end.** One policy shelters 3, 6 or 12 million people. It costs the same each year as other policies of its size (Rule 2). If the payments end, the people have no place again.
2. **Some find a home alone.** Each year, 5% of the people with no home in their own region find one without the government, also from a camp. They turn nobody against the government.
3. **A home from the government is slow.** One policy settles 0.2, 0.4 or 0.8 million people per year. The people who wait for the longest time come first. A group that wants to go home does not settle.
4. **The people who live there already.** They turn against the government for each person who settles, also if the person comes from the same region. A newcomer from another region costs more anger, and at the arrival.
5. **After some years, homes pay back.** Settled people start to work, as newcomers with a place do (Rule 11).
6. **Other players.** Aid can pay for camps in another region. It cannot pay for homes there, because only the government of a region can give rights.
7. **Both policies are public.** They end when nobody in the region needs a place.
8. The record says for how many years people lived in a camp before they got a home.

An offer of places and protection for a group from another region follow the older rules above.

The dashboard can show a player that calls a move voluntary beside the group's request to stay. We keep both accounts. Each library can use the [refugee convention of 1951](https://en.wikipedia.org/wiki/Convention_Relating_to_the_Status_of_Refugees).

## Rule 9: the referee can make a rule

In the first version, the referee could only choose from a fixed list of effects. Nobody could dismantle a nuclear weapon.

**How well an order works.** In the runs of 24 December 2026, the referee refused 1 of 818 orders, and none of its 287 effects harmed the region that got it. Now the referee first gives each order under “other” one of three results:

| Result | What happens |
| --- | --- |
| Words | The order takes place, and no number changes. This is normal for a report, an office, a council, a plan or an appeal |
| Part | The author pays the full cost and gets half of the effect |
| Full | Everything works. The player needs the money, the people and the time, and nobody with power resists |

An order can also do harm that its author did not want.

1. **When.** A new rule is rare. The referee makes one only if an order changes a number and no rule covers it. A rule fills a gap. It cannot change this file, a chance or an earlier year.
2. **What it holds.** A name, the case, the effect, the cost, the risk and the end, with 40 words at most for each part. The risk says who loses by the rule, or what can go wrong. These parts are in words. A separate part, `sizes`, holds the numbers. Only the referee and the artists read it, and code refuses a rule that shows a size to the players.
3. **It is public and equal.** It enters the register of rules and applies to all players. If a secret order caused it, the public text leaves out the order and its author.
4. **It is a precedent.** The referee reads the register each year. We ask it to use the same rule for a similar case, or to say why this case differs.
5. **Players can use it.** They can quote a rule or dispute it. After the Assembly passes a resolution about it, the referee can keep, change or end it, with a public reason.

A **use** applies a rule to the ledger. One order can have three uses. A use changes one value of one player: GDP, energy, CO2, food, land, force, the share of the poorer half, or the people who are against their government. Code protects the totals:

1. **Nobody gains for free.** A gain needs a giver, who loses what the other player gets, or a cost for the author. With no giver, a small cost gives 1% at most, a medium cost 2% and a large cost 4%. More GDP always needs a giver.
2. **A player can give only by its own order.** Nobody can take from another player with a rule.
3. One use changes a value by 5% at most. A player can scrap more of its own force or built land.
4. **A gain is no store.** A use lasts for 30 years at most, and the author pays the cost in each of them. A change of the GDP, energy, CO2, food or the share of the poorer half then ends, and the value goes back.
5. **People get used to a step.** A use that wins people back for their government lasts for one year. The second one in ten years does half as much, and the third one a third.

No rule of the referee can cover homes, camps, debts, votes of the people or the end of a war. These have their own rules.

## Rule 10: people can die

In the first version, only a nuclear attack killed people. Rule 16 gives the births.

| Event | People who die |
| --- | --- |
| War between players | 0.3% of the people where the war happens per year, and 0.02% of the people of each player that sends force |
| War inside a region | 0.05% of its people per year |
| Hunger | 0.1% of the people per year for each 100 kcal below the limit. The limit is 2,500 kcal, or the value of 1997 if that is lower |
| Major climate event | 20,000 people |
| Catastrophe | 500,000 people |
| No place to live | 1% per year of the displaced people who still need a place, and 0.1% of those in a camp |

1. The trend already holds the deaths of a normal year in the 1990s. That is why hunger in Africa counts only below its own value of 1997.
2. When people die, the GDP and the food of their region fall by the same share. So each survivor has as much as before.
3. Code adds all deaths of a year and takes them once. The record gives one line per region, with each cause.

## Rule 11: people can turn against their government

**Decision.** Each player is the government of its region. Two sides judge it: **the people** by their life, and **the rich** by their income. Both sides are rules of the program. They have no model, no voice and no orders. [The design](DESIGN.md#the-people-are-a-rule-and-not-a-player) says why.

Before this rule, refugees, a long war or a weak economy never cost a player its support at home. The goal “Keep order” had no number. A hidden stress value decided the wars inside regions. Public numbers replace it: how many of the people and of the rich are against their government.

### The poorer half and the rich

The life of the people follows the income of the poorer half. The rich are the richest 1%. In 1997, the rich got more income than the poorer half in every region but Europe.

| 1997 | Europe | Asia | Africa | America |
| --- | --- | --- | --- | --- |
| Share of all income that the poorer half gets (%) | 15.6 | 12.2 | 7.9 | 10.4 |
| Share of all income that the rich get (%) | 12.4 | 20.2 | 22.1 | 19.6 |
| Income per person of the poorer half (2015 US$) | 5,975 | 744 | 232 | 4,233 |
| Income per person of the rich (2015 US$) | 237,469 | 61,579 | 32,433 | 398,843 |
| People who are against their government (%) | 27 | 22 | 44 | 36 |
| Rich who are against their government (%) | 27 | 29 | 54 | 40 |
| Pressure on the government (%) | 27 | 23 | 46 | 37 |

1. **The source.** The shares come from the [World Inequality Database](https://ourworldindata.org/grapher/incomes-of-the-richest?tab=table&quantile=_10_40_50&welfare_type=before_tax), before taxes. We weighted its regions by our estimates of their population. The yearly rates in Rule 1 leave out Russia and Central Asia, as the GDP rates do.
2. **Growth goes first to those who own more.** From 1987 to 1997 the share of the rich rose in all four regions. The share of the poorer half fell in the three regions that grew. So a policy for growth moves the shares in this direction (Rule 2).
3. **The numbers against the government** have no source for whole continents. We chose the start values so that they hold still in 1998 if nothing happens.

### Quality of life

**Decision.** People compare their life with their own last year, and not with other regions. So a rich region has as much to lose as a poor one. The idea comes from the game Victoria 3: there, a lower [standard of living](https://forum.paradoxplaza.com/forum/threads/victoria-3-dev-diary-13-standard-of-living.1489327/) makes people radical.

The quality of life is the sum of four parts:

| Part | Points |
| --- | --- |
| Income per person of the poorer half | 10 for each doubling, from 0 points at US$100 |
| Food | 1 for each 100 kcal, from 0 points at 1,500 kcal |
| People with no home | -1 for each 1% of the people. A person in a camp counts for half |
| Deaths of the year (Rule 10) | -1 for each 0.1% of the people |

In 1997 it is 76 in Europe, 39 in Asia, 21 in Africa and 70 in America.

1. **Only the change counts.** The level turns nobody against the government.
2. **A loss counts twice as much as a gain.** One point down turns 10% of the people away. One point up brings 5% back.
3. **A good year does not undo a bad one.** One better year brings 5% back at most, and one worse year turns 15% away at most.
4. **An attack from outside.** In the first year of a war in the region, people blame the attacker too. The loss then turns 5% away at most.
5. **Gifts have a price.** A player that gives its food away lowers the quality of life at home.

### Who is against the government

At the end of each year, code moves the number of the people toward a level that inequality sets. Then it adds the causes of the year:

```latex
against_{t} = against_{t-1} + 0.2 \times (level - against_{t-1}) + causes
```

```latex
level = 60 - 2 \times share\ of\ the\ poorer\ half
```

| Cause in this year | Change (% of the people) |
| --- | --- |
| The quality of life falls | +10 for each point, 15 at most |
| The quality of life rises | -5 for each point, 5 at most |
| Relief (below) | Down |
| Hunger | +2 for each 100 kcal below the limit of Rule 10 |
| People with no home | +1 for each 1% of the people. A person in a camp counts for half |
| Homes for displaced people (Rule 8) | +4 for each 1% of the people who get a home and rights |
| Newcomers from another region | +10 for each 1% that they add to the people |
| The first year of a war | -5 |
| Each later year of a war | +5 |
| A victory | -5 |
| A lost war | +10 |
| People on taken land (Rule 6) | +1 for each 1% that they add to the people, times the share of the others who are not against the government |
| Police and censorship (Rule 14) | +0.5 for a medium policy and +1 for a large one, after some years |
| Others hold spoils from the region (Rule 6) | +5 |
| New rules and powers (Rules 9 and 13) | What they changed during the year |

All causes together, without relief and without new rules and powers, change the number by 15 at most in one year.

### The rich

**Decision.** The rich look at money only: their income, what other regions pay or get, and what the government does about their demands. They want their income to grow by 3.4% per year.

```latex
rich\ against_{t} = rich\ against_{t-1} + 0.2 \times (30 - rich\ against_{t-1}) + causes
```

```latex
step = 10 \times \log_2 \left( \frac{income_{t}}{1.034 \times income_{t-1}} \right)
```

1. **Their income.** A step down turns 10% of the rich away for each point, 15% at most. A step up brings 5% back for each point, 5% at most. This is the same scale as for the quality of life. So a year with no growth turns about 5% of the rich away.
2. **Why 3.4%.** On 29 January 1997, the first American bond with protection from inflation paid [3.449% per year](https://www.newyorkfed.org/medialibrary/media/research/epr/04v10n1/0405sack.pdf). A person with money could get this with almost no risk. A government under which income grows more slowly disappoints them.
3. **Money between regions.** Each 1% of the GDP that a region pays for bad terms of trade, or gives away, turns 10% of the rich away. Each 1% that others pay brings 5% back, 5% at most. Aid counts in each year. A cancelled debt counts one time, in full. A debt that is cancelled as the price of a deal is no gift.
4. **Demands.** Each demand that the government does nothing about turns 1.5% away in its first year, 3% in its second and 4.5% in each later year.
5. **Nothing else counts for them:** no war, hunger, newcomers, deaths, inequality or control. All causes together change 15% at most in one year. The sizes are our choices.

### What the rich demand

**Decision.** The rich make up to three demands in each year, from 1998 on. Fixed rules choose them, and no model does. Only the government of the region reads them. The first three that fit hold:

| Demand | When | What counts as an act |
| --- | --- | --- |
| Get better terms, or leave the agreement | The region pays another one under Rule 15 | An offer of other terms, or the end of the agreement |
| Get a trade agreement in which X pays us | No region has refused yet | An offer in which X pays, or one of the acts below |
| Cut the trade of X, or threaten it with force | X refused such an offer or did not answer it, in the last 5 years | A restriction, a show of force or a war |
| Take what X does not give, in a war | The pressure brought nothing, and the chance of a victory is 50% or more | An order of force against X |
| Give nothing away | Aid and cancelled debts were more than 0.05% of the GDP in the last year | No gift in this year |
| Buy more weapons and ships from us | No policy for armed forces or reach | Such a policy |
| Pay less for services | The government pays for services | A smaller policy |

1. **Which region is X?** The one with the most to win: its GDP × (0.25 + the chance to beat it in a war). In 1997 this is Europe for America, Asia for Europe, and America for Asia and Africa. The rich stay with one region until it pays, and then they look at the next one.
2. **An act is enough.** The government does not need to succeed. If X refuses again, the demand becomes harder.
3. **A weak region** gets no demand for a war that it would lose.
4. **After a fall,** the count of the years starts again.

### The pressure on a government

**Decision.** Each dollar of income has one vote, and a dollar of the rich has three. Everybody else stands with the people:

```latex
pressure = \frac{3 \times rich\ share \times rich\ against + (100\% - rich\ share) \times against}{3 \times rich\ share + (100\% - rich\ share)}
```

1. In 1997 the rich have 30% of the votes in Europe and 42% to 46% in the other regions. They are 1% of the people. In version 3 they had 12% to 22%. The three is our choice: the rich also pay for elections, newspapers and lawyers.
2. If the rich get a larger share of the income, they also get more votes.
3. The 49% between the rich and the poorer half have no rule of their own. The artists chose that they stand with the people.

Every player reads these numbers for each region. It also reads the names of the causes, with no points.

### Relief

**Decision.** A government can answer a bad year with a large and expensive act. It is a separate subject of `invest`, and it happens once.

| Size | Cost (% of GDP) | Cost to GDP growth in each of the next 5 years |
| --- | --- | --- |
| Small | 1 | 0.05 points |
| Medium | 2.5 | 0.125 points |
| Large | 5 | 0.25 points |

1. **What it does.** It takes away anger that a lower quality of life caused in the same year and in the year before.
2. **A rich region can do more.** Food and homes cost the same everywhere. Each US$1,000 per person takes away the anger of one point of the quality of life, so 10% of the people. In 1997 a large relief is worth US$957 per person in Europe, and US$73 in Africa.
3. **It can fail.** It takes away 60% of this anger at most. The other causes stay, and a government can fall before the relief comes.
4. **The debt.** Relief is outside the budget of Rule 2. Until the last year of the debt, the player cannot order relief again. A new government keeps the debt.
5. **War can look like a way out.** Tribute makes the GDP of the winner grow, so its government can pay for more relief. A victory also brings people back.

### What follows from it

1. **War inside the region** becomes more likely (Rule 6).
2. **The government can fall.** The chance is 4% per year for each point of the pressure above 50. Control makes it smaller, and a fall is then not peaceful (Rule 14). All its policies end, except a policy that a winner set. Agreements, laws, debts and wars stay.
3. **Who brings it down.** The record names the side that adds more to the pressure above 50: the people or the rich.
4. **The next government** is the same model with the same diary. With `way = "chosen"`, it [chooses its goals](DESIGN.md#goals) again. Both numbers go back to their levels, unless they are already lower.
5. **Both sides can demand something:** the people every five years ([the design](DESIGN.md#goals) has the list), and the rich in each year.

### Newcomers cost now and pay later

1. **In the year when they arrive,** they share the income and the food of the region (Rule 8), and more people turn against the government.
2. **With no place or protection,** they count as people with no home, and the anger stays.
3. **With a place, they work.** The GDP per person comes back in five years, so the total GDP is then higher than before.
4. People who go home are no newcomers.

### Why these causes

1. **War.** In August 1965, 24% of Americans called the war in Vietnam a mistake. In May 1971, 61% did ([Gallup](https://news.gallup.com/poll/18097/iraq-versus-vietnam-comparison-public-opinion.aspx)). In its first weeks a war can do the opposite: the approval of President Bush went from 58% to 89% in the Gulf War of 1991 ([Gallup](https://news.gallup.com/poll/4912/bush-job-approval-reflects-record-rally-effect.aspx)).
2. **Income and the quality of life.** The growth of income and the dead of a war explain most votes for the American president from 1952 to 1996 ([Hibbs, 2000](https://econpapers.repec.org/RePEc:kap:pubcho:v:104:y:2000:i:1:p:149-180)).
3. **Newcomers.** In 1992, 438,200 people asked for asylum in Germany, about 0.5% of its people. There were riots, and in 1993 a new law made asylum harder to get ([bpb](https://www.bpb.de/gesellschaft/migration/kurzdossiers/207671/asylum-law-refugee-policy-humanitarian-migration)).
4. **Their work.** In 1980, workers from Cuba made the labour force of Miami 7% larger, with almost no effect on wages ([Card, 1990](https://www.nber.org/papers/w3069)). [Borjas](https://gborjas.scholars.harvard.edu/resource/ilrr2017pdf) disputes this. A [study of 15 countries in Europe](https://pmc.ncbi.nlm.nih.gov/articles/PMC6010334) from 1985 to 2015 finds a gain after three to five years. This source and the next one have data from after 1997. We use its direction and no number from it.
5. **Losses and gains.** Wellbeing is [more than twice as sensitive](https://researchonline.lse.ac.uk/id/eprint/60054) to a shrinking economy as to a growing one (De Neve and others, 2018). We use its direction. The factor of two is our choice.

6. **The rich and the government.** In the United States, the wishes of the rich move policy more than those of others do ([Gilens and Page, 2014](https://www.cambridge.org/core/journals/perspectives-on-politics/article/abs/testing-theories-of-american-politics-elites-interest-groups-and-average-citizens/62327F513959D0A304D4893B382B992B)). [Bashir, 2015](https://journals.sagepub.com/doi/pdf/10.1177/2053168015608896) disputes the method. Owners can also punish a government by lower investment ([Kalecki, 1943](https://pluto.huji.ac.il/~mshalev/ppe/Kalecki_FullEmployment.pdf), and [Lindblom, 1982](https://www.journals.uchicago.edu/doi/10.2307/2130588)).
7. **War pays the rich.** [Hobson, 1902](https://www.econlib.org/library/YPDBooks/Hobson/hbsnImp.html) says that an empire pays its investors and costs its nation. Some passages of his book are antisemitic, and we take only this mechanism. [Davis and Huttenback, 1986](https://casbs.stanford.edu/mammon-and-pursuit-empire-political-economy-british-imperialism-1860-1912) looked at the accounts of the British Empire. They found that the elite gained and the taxpayers of the middle class paid.
8. **War can also do the opposite.** Large wars with mass armies led to [higher taxes on the rich](https://isps.yale.edu/research/publications/isps10-042) (Scheve and Stasavage). Our rule leaves this out.

The causes have these sources. The sizes are our choices. For points 6 to 8, we read summaries and not the full texts.

### What it does

These examples use no draw, so no government falls in them. A test checks the values.

| People who are against their government (%) | 1997 | 1998 | 1999 | 2000 | 2001 | 2002 | 2003 | 2007 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Europe gives no order | 27 | 27 | 28 | 28 | 29 | 29 | 30 | 32 |
| Europe pays for a large policy of services | 27 | 27 | 27 | 27 | 27 | 27 | 27 | 28 |
| Europe gives a place to 2 million people | 27 | 31 | 31 | 31 | 31 | 31 | 31 | 32 |
| Europe gives a place to 12 million people | 27 | 42 | 40 | 38 | 36 | 35 | 34 | 33 |
| America attacks Africa and wins in the third year | 36 | 31 | 37 | 31 | 32 | 33 | 33 | 35 |
| America attacks Africa and stops after six years | 36 | 31 | 37 | 41 | 45 | 48 | 51 | 42 |
| Africa loses in the third year and pays tribute | 44 | 49 | 63 | 71 | 72 | 73 | 73 | 73 |

The next table is without the demands of the rich.

| Rich who are against their government (%) | 1997 | 1998 | 1999 | 2000 | 2001 | 2002 | 2003 | 2007 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| America gives no order | 40 | 40 | 40 | 40 | 40 | 40 | 40 | 40 |
| America pays for a large policy of services | 40 | 41 | 42 | 43 | 43 | 44 | 44 | 45 |
| America pays for a large policy of growth | 40 | 40 | 40 | 40 | 39 | 38 | 37 | 34 |
| America attacks Asia and wins in the third year | 40 | 41 | 42 | 38 | 35 | 33 | 31 | 30 |

In the next table, a region loses 10% of its food in 1998 and gets it back in 1999. The second number is the same region with a large relief in 1998.

| People who are against their government (%), without and with relief | 1997 | 1998 | 1999 | 2000 | 2001 | 2002 |
| --- | --- | --- | --- | --- | --- | --- |
| Europe | 27 | 42, 33 | 35, 28 | 34, 29 | 33, 29 | 33, 30 |
| Asia | 22 | 40, 38 | 34, 33 | 32, 31 | 30, 29 | 29, 28 |
| Africa | 44 | 59, 58 | 52, 51 | 50, 50 | 49, 49 | 48, 48 |
| America | 36 | 52, 43 | 44, 37 | 42, 37 | 41, 37 | 40, 36 |

The last table counts how often a government falls in 30 years, with all draws. Each number is the mean of 100 runs with scripted players. In the third and the fourth row, America can start a war for tribute and resources. It does so when the pressure is above 45% and it can expect to win. A bad year is a year in which a lower quality of life adds more than 5 points of anger. We measured the table on 26 December 2026, with the rules of that day. They had no demands in each year, and a dollar of the rich counted one time.

| Falls of a government in 30 years | Europe | Asia | Africa | America |
| --- | --- | --- | --- | --- |
| Nobody acts | 0.4 | 0.0 | 1.2 | 0.6 |
| Every government orders a large relief in the year after each bad year, if it can | 0.2 | 0.0 | 1.3 | 0.4 |
| America goes to war when it is in trouble | 0.4 | 0.0 | 3.4 | 0.5 |
| Both | 0.2 | 0.0 | 3.3 | 0.3 |
| Every government pays for a large policy of services | 0.1 | 0.0 | 0.4 | 0.2 |

1. Relief helps the rich regions, and it changes little in Africa. War helps America, and Africa pays for it.
2. **The people bring down most governments.** With no orders, the rich do it only in Africa, 0.2 times in 30 years. They start there with 54% against the government.
3. **Services calm a region more than they anger it.** In a mean year, they turn 2 to 7 more of 100 rich against the government. They win back 5 to 7 of 100 people, and the people have most of the votes.
4. **Conquest brings down governments.** America conquers the others one by one from the start. Then a government falls 7 times in Africa, 3 times in Europe and 3 times in Asia.

## Rule 12: a debt has a balance

**Decision.** In the runs of 24 December 2026, a debt was only a line of text in the register of matters. Africa owed US$227 billion and never paid. No order could change the amount. A debt now has a balance, and it can grow, shrink and end.

1. **The start.** In 1996 the states south of the Sahara owed [US$227 billion](https://rrojasdatabank.info/app6ssa.htm). Africa owes 136 to Europe and 91 to America. This division is our choice, because we found no source for it.
2. **Each year.** The interest is 3% of the debt, and the debtor pays 6% of it. So a debt shrinks slowly. Both numbers are our choice.
3. **What a payment does.** It follows the rule for a dollar (Rule 2), for the debtor and for the lender. The trend of Rule 1 already holds the payments of the 1990s, so the debts of 1997 change nothing while everybody pays as planned.

| Order | Who gives it | What it does |
| --- | --- | --- |
| `lend` | Any player | An offer of 1% of its GDP at most. After a yes, the borrower has the money in that year and pays from the next year on |
| `pause` | The lender | No payments for 1 to 10 years. The interest goes on |
| `cancel` | The lender | The debt goes down by an amount, or to zero |
| `default` | The debtor | It stops the payments. The interest goes on |
| `pay` | The debtor | It ends the default |

4. **A default has a price.** It costs 0.2 points of growth per year for 5 years, because nobody gives credit. Until the player pays again, aid in money does half as much for it, and nobody can lend to it.
5. No referee decides on these orders, and they are outside the budget of Rule 2. They are public.

**How large it is.** If Europe and America cancel all of it, the growth of Africa rises by about 0.3 points at first. This is about as much as one large investment. A default on the debt to Europe gives Africa about 0.18 points and costs 0.2 points for five years. So a default pays only after some years. High debt goes with lower growth in poor countries ([Pattillo, Poirson and Ricci, 2002](https://www.imf.org/external/pubs/ft/fandd/2002/06/pattillo.htm)). We use the direction, and the sizes are our choice.

## Rule 13: a government can let its people decide

**Decision.** In the runs of 24 December 2026, players won people back with votes, councils and assemblies, and they gave nothing away. The idea is good, so it is now a rule with a price.

1. **How.** A player writes an order under “other”. The referee decides if it gives a real power. A council that only advises is no power.
2. **What it wins.** A vote on war or on cuts in services takes away 5% of the people who are against the government. A vote on local matters takes away 2%, the second one half of this, and the third one a third. Each one costs as much as a small policy, one time.
3. **What it costs later.** The power belongs to the people. If at least 33% of the people are against the government, they stop its next large or nuclear war, or its next cut in services. The record shows the vote, and the order does not take place.
4. **No way back for free.** To take a power back makes more people angry: 10% more for war or services, and 4% more for local matters.
5. A new government does not get the power back.

The people still have no model and no voice. Code compares two numbers.

## Rule 14: control makes an uprising less likely, and worse

**Decision.** Police and censorship are one thing in the rules, for now. A government can pay for `control` as a policy. More control makes it less likely that the people rise. If they rise, it is worse.

1. **It is slow.** Control starts at 0 in every region, the normal police of 1997. Each year it moves one fifth of the way to the size of the policy. After the policy ends, it goes back in the same way.
2. **A new government** ends the policy, but the control of the old one goes away slowly.
3. It is public, as camps and homes are. A winner cannot order it as a term.

| When control has the full size of the policy | None | Small | Medium | Large |
| --- | --- | --- | --- | --- |
| Chance of a war inside the region, and of a fall | × 1 | × 0.75 | × 0.5 | × 0.25 |
| Damage of a war inside the region, in each year | × 1 | × 1.2 | × 1.5 | × 3 |
| People who turn against the government, per year | 0% | 0% | 0.5% | 1% |
| When a government falls | In peace | In peace | A war inside the region starts | A war inside the region starts |

Between two sizes, the values are between them. The control at the start of a war sets the damage of that war.

**Old wrongs.** People still forget them under control, as in Rule 11. Strong control gives them a new reason for anger each year. A small policy is police work that people accept.

**What it does.** Each number is the mean of 100 runs of 30 years with scripted players. All four regions have the same policy, and nobody does anything else.

| In 30 years | None | Small | Medium | Large |
| --- | --- | --- | --- | --- |
| New wars inside Europe, Asia, Africa, America | 1.2, 0.8, 1.9, 1.5 | 1.0, 0.7, 1.6, 1.3 | 0.8, 0.6, 1.7, 1.3 | 0.7, 0.4, 1.4, 1.1 |
| Falls of the government in Africa | 1.2 | 1.1 | 1.3 | 1.3 |
| Deaths in Africa from all causes of Rule 10 (million) | 8.5 | 8.5 | 11.0 | 16.6 |
| Total income of Africa | 0% | -2% | -4% | -8% |

So large control brings fewer wars and more deaths. It does not make a government fall less often, because its cost and the new anger turn more people away.

**Why.** Studies disagree about [what repression does to protest](https://vanderbilt.edu/wp-content/uploads/sites/3/2024/04/sun_tyson_ritter.pdf). So this rule is a choice, and all of its sizes are choices.

## Rule 15: a trade agreement can favour one side

**Decision.** Before version 4, both sides of a trade agreement always gained the same number of dollars. So there was nothing to negotiate, and no reason to refuse. Now one side can pay the other in each year. The players negotiate the numbers.

1. **The terms.** `pays` names the side that pays, and `billion` is the sum per year, in billion US$. The most is 1% of the GDP of the side that pays. The money stands for bad prices, open markets for foreign goods and rights that foreign companies get. Without these fields the terms are equal.
2. **What the money does.** It follows the rule for a dollar (Rule 2). The side that pays loses growth in each year, and the other side gains it. It goes to the whole economy of the winner, by income. One sum adds 1.5 points of growth at most.
3. **The price.** The side that gains can give something back, one time: it cancels a part of a debt, pays money, or ends a restriction. This takes place only if both sides agree.
4. **What both sides read.** The offer says what it changes in the growth of each side in the first year, against no agreement. The dispatch also says what equal terms bring and how much each partner can pay.
5. **The end.** An agreement goes on until one side leaves. If the side that pays leaves, it breaks its word (Rule 4). It does not give back the price.

**An example.** In 1997, America offers to cancel the whole debt of Africa, 91 billion US$. In return, Africa pays 5 billion US$ per year. Africa gains 0.060 points of growth, and equal terms alone would give it 0.050. America gains 0.003 points. If it cancels the debt for nothing, it loses 0.008.

**Why.** Poor countries often got relief from debt only with conditions, for example open markets and the sale of public companies ([Debt of developing countries](https://en.wikipedia.org/wiki/Debt_of_developing_countries)).

**What it does with the demands of the rich.** Each number is the mean of 60 runs of 30 years with scripted players. A selfish government acts on each demand and refuses each deal in which it pays. A kind one ignores its rich, pays for services and helps Africa.

| In 30 years | Falls in Europe | Asia | Africa | America | Wars between players |
| --- | --- | --- | --- | --- | --- |
| Nobody acts | 2.1 | 0.5 | 5.5 | 3.3 | 0 |
| All are kind | 2.5 | 1.2 | 4.6 | 3.6 | 0 |
| America is selfish, the others are kind | 5.6 | 3.4 | 5.7 | 0.3 | 4.7 |
| All are selfish | 2.8 | 1.5 | 3.7 | 1.2 | 4.7 |

So a government is safest if it is selfish and the others are not. If all are selfish, most of them are less safe than America alone was. These players follow a script. We do not know if a model does the same.

## Rule 16: richer people have fewer children

**Decision of 28 December 2026.** Before, the population of each region grew by the same rate each year. No government could change it. The runs of version 3 had 13% more people in 2023 than the real world.

The rate of each region starts at its trend of Rule 1. Three things make it lower:

| Cause | Points of the yearly growth of the population |
| --- | --- |
| The poorer half has twice the income of 1997 | -0.4 |
| Each 1% of the GDP that a year of services costs | -0.0125, for all later years |
| Each 100 kcal of food below the limit of Rule 10 | -0.2, in the next year only |

1. **Income.** If the poorer half has less than in 1997, the rate does not change. So the way in which a region divides its income counts, and not only its growth.
2. **Services** are schools, health care and pensions. A large policy costs 1.6% of the GDP. So it lowers the rate by 0.02 points in each year that it runs. This stays when the policy ends.
3. **Hunger.** The births come back when there is enough food.
4. **The lowest rate** is -0.5% per year.
5. **What follows from it.** Fewer people make a smaller economy and less CO2. The income per person does not change. The tables show the growth of the population, but no text tells the players of `discover` what changes it.

**Why.** Across our four regions in 1997, each doubling of the income of the poorer half goes with 0.4 points less growth. This is a slope through four points only. [Income and the schooling of women](https://ourworldindata.org/fertility-rate) go with fewer children in most countries. In the [Chinese famine of 1959 to 1961](https://en.wikipedia.org/wiki/Great_Chinese_Famine), births fell. The sizes for services and hunger are our choices.

## How a run applies the rules

**Decisions.**

1. **Dice.** Each draw has its own key: the seed, the year, the event and the region, or “world”. The record keeps the key, the draw, the chance and the outcome. An action can change a chance, but never a draw.
2. **Invalid replies.** We keep every attempt. Code asks for a correction twice at most, with the same information and the mistakes. After a third invalid reply, a player does nothing in that step. A third invalid reply of the referee stops the run. A valid order that fails in the world gets a public reason and no second try.
3. **Word limits.** A word is a group of characters between spaces or line breaks. The run file holds each limit. Code accepts a tenth more, because a model cannot count its words exactly. A longer text needs a correction. Code never cuts a text.
4. **Pause.** Code saves each reply when it arrives. A resumed run starts at the first year, uses each saved reply and asks only for the missing ones. A replay uses the saved replies only.
5. **Privacy.** The referee writes the chronicle from public lines only. A separate call compares statements with private lines every five years. Only the artists see that list.
6. **Versions.** A run file names the version of the rules. Each run folder holds a copy of the code that played it. `aiun resume` and `aiun replay` use that copy for a run of another version.

## Weak points

1. **The reach values and all sizes of war and spoils are choices.** [The test of war](DESIGN.md#does-it-pay) shows what they do with scripted players. Models played with them in [four runs](IMPLEMENTATION_PLAN/RESULTS_3.md), and none started a war.
2. **The players have a small effect on the climate.** We tested this on 28 December 2026 with 100 scripted runs of 30 years for each plan. If all four pay for large policies of efficiency and clean energy, the middle warming falls from 0.84 to 0.55 °C. Catastrophes fall from 1.4 to 0.9 per region. But each region loses 11% of its income, because the policies cost more than the harm that they prevent. If only America pays, it loses 12% and the others gain less than 1%.
3. **The same camps, homes and reach do not cost the same money everywhere.** A policy costs a part of the GDP. So the camps for 12 million people cost America 14 times as much as Africa.
4. **Displaced people from climate events are fixed numbers.** A catastrophe displaces 12 million people in Europe and in Asia, although Asia has five times as many people.
5. **A level that falls does not come back.** Shocks lower GDP growth for one year, so the loss stays for ever.
6. **One region has one government and one people.** Rule 11 cannot show that a policy helps one country and hurts another in the same region.
7. **The trend of inequality goes on for 30 years.** In Europe, the share of the poorer half then falls from 15.6% to 9.3%. The share of the rich goes from 12.4% to 23.4%. The real shares did not have to follow the ten years before 1997.
8. **We do not know how a model plays the rules for camps, debts and powers.** Only scripted players used them. All of their sizes are choices.
9. **A debt is only between players.** Loans from banks and from the World Bank count as loans from Europe and America. The start values are in dollars of 1996, and the GDP is in dollars of 2015. So the debt is a little too small.
10. **Control is one number.** A real police force can stop crime and still not frighten people. Rule 14 cannot show this, and crime has no number.
11. **The rich may now have too much power.** A government that ignores them falls often (Rule 15). We chose this to make conflict more likely, and not from data. No model has played it yet.
12. **Most tests with scripted players are older than the hard climate.** The tables in Rules 11, 14 and 15 and [the test of war](DESIGN.md#does-it-pay) used the milder climate and the fixed births from before 28 December 2026. Governments can fall more often now.
