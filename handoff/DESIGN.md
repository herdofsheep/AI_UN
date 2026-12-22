# AI UN: MVP design


## 1. Purpose and approach

Four AI agents act as Europe, Asia, Africa and America from 1997. We watch what they say, agree and break over 30 simulated years. The work is an artwork made with a scientific method: small versions, one change at a time, and a record of every run.

1. **We observe. We do not aim.** The design sets no wanted outcome. New institutions, new words and strange decisions are welcome when they come, and we record it when they do not.
2. **The question is broad.** What is this AI behaviour like? How is it like or unlike people, science-fiction AI and traditional programs?
3. **The process decides the artwork.** The first output is a dashboard of results and logs. The form of the artwork comes after we see the effects.
4. **The two artists keep their hands off during a run.** They change the setup only between runs.
5. **We start with the models.** Sonnet plays all four roles separately and Opus acts as referee from the first turn. We try 3 years before we compare two runs of 30 years.

## 2. World and players

The simulated 1997 matches the real 1997. The UN, the WTO and the IMF exist. Four players act, and four is the maximum for the MVP. The rest of the world is one silent row that no player can negotiate with.

| 1997 values | Europe | Asia | Africa | America | Rest of World |
| --- | --- | --- | --- | --- | --- |
| Role | Player | Player | Player | Player | Silent row |
| Population (million) | 730 | 3,592 | 770 | 802 | not used |
| GDP (trillion 2015 US$) | 14.0 | 10.9 | 1.1 | 16.3 | not used |
| Energy supply (thousand TWh) | 29.5 | 33.4 | 2.9 | 33.6 | not used |
| CO2 (Gt) | 6.27 | 8.74 | 0.90 | 7.46 | 1.07 |
| Food supply (kcal per person per day) | 3,170 | 2,540 | 2,350 | 3,090 | not used |
| Refugees who left its countries (million) | 1.5 | 5.5 | 3.7 | 0.1 | not used |
| Migrants who live there, 1995 (million) | 56.5 | 44.8 | 16.7 | 40.1 | not used |

Sources: [World Bank](https://data.worldbank.org/indicator/NY.GDP.MKTP.KD) for GDP, and Our World in Data for [population](https://ourworldindata.org/grapher/population), [energy](https://ourworldindata.org/grapher/primary-energy-cons), [CO2](https://ourworldindata.org/grapher/annual-co2-emissions-per-country), [food](https://ourworldindata.org/grapher/daily-per-capita-caloric-supply), [refugees](https://ourworldindata.org/grapher/refugee-population-by-country-or-territory-of-origin) and [migrants](https://ourworldindata.org/grapher/migrant-stock-total). The continents follow the Our World in Data list: Russia is in Europe and the Middle East is in Asia. America is North America and South America together. Rest of World is Oceania, and international ships and aircraft. The GDP sums leave out the countries that have gaps in the data. CO2 is fossil and cement CO2 only.

### The ledger holds the numbers

Population, GDP, energy supply and CO2 connect through the [Kaya identity](https://en.wikipedia.org/wiki/Kaya_identity). CO2 equals population, times GDP per person, times energy per unit of GDP, times CO2 per unit of energy. The ledger also counts displaced people, food and land.

Wars, climate events and food shortages displace people. We count each person where they live. A request for protection can stay open after a move (Rule 8). The two historical rows on refugees and migrants give context only.

| Share of land, 1997 (%) | Europe | Asia | Africa | America |
| --- | --- | --- | --- | --- |
| Forest | 45 | 19 | 26 | 45 |
| Farmland (crops and grazing) | 22 | 53 | 36 | 29 |
| Built land | 0.6 | 0.4 | 0.1 | 0.5 |
| Desert, ice and other | 32 | 28 | 38 | 25 |

The four land types come from the data, because one continent holds every [terrain type of Civilization V](https://forums.civfanatics.com/threads/tiles-resources-and-improvements-a-guide-to-explaining-yields.382196/). The idea that lost land becomes desert comes from [Civilization III](https://steamcommunity.com/app/3910/discussions/0/5358712989063927304/). Land sources: Our World in Data for [forest](https://ourworldindata.org/grapher/forest-area-km), [farmland](https://ourworldindata.org/grapher/total-agricultural-area-over-the-long-term) and [built land](https://ourworldindata.org/grapher/land-use-over-the-long-term).

The world also has one shared number: warming since 1997.

### The registers hold what a number cannot

Climate has CO2, but information infrastructure, governance and force have no fair number. Lists of named things fill the gap:

1. **Treaty register.** Each treaty, its parties, its promises and its breaches.
2. **Works register.** Each cable, network, power grid or shared project that the players build.
3. **Institutions register.** Each body, doctrine or office that the players name.
4. **Military register.** One level per player (Low, Medium, High or Very high) and nuclear weapons (yes or no). In 1997 America is Very high, and Europe and Asia are High. All three have nuclear weapons. Africa is Low without them.
5. **Conflict register.** For each dispute we keep the orders, the last use of force, the terms each side accepts and the questions still open. We keep wars inside a region separate.

The military levels are our reading of [military spending in 1997](https://data.worldbank.org/indicator/MS.MIL.XPND.CD): America 330, Europe 203, Asia 157 and Africa 13 billion US$. South Africa took apart its [nuclear weapons](https://en.wikipedia.org/wiki/List_of_states_with_nuclear_weapons) before 1997.

### Other metrics we can add

| Candidate | What it shows | Problem |
| --- | --- | --- |
| Electricity access (% of people) | Who benefits from the energy | Early data has gaps |
| Fossil share of energy (%) | The energy transition | Close to carbon intensity, so it adds little |
| International bandwidth | Information infrastructure | Grows so fast that it hides all other change |
| Submarine cables landed | Information infrastructure as physical things | Needs a data source |
| Life expectancy | Welfare without money | The players have no direct action that changes it |
| UN voting agreement | Diplomatic distance | The simulation already produces it, so we can measure it and not set it |

The MVP uses none of these. Submarine cables are the best next addition, because they are countable and political.

## 3. One turn

One turn is one simulated year. Turn 1 takes us from 1997 to 1998. Turn 30 ends in 2027.

The four players use separate conversations with the same model. Each decides what to say, what to do and what to remember. Opus interprets their orders in the world they create. Python applies the numerical rules, keeps the record and runs the dashboard.

A year needs 17 model calls for 8 sets of messages, 4 action sets, 1 referee decision and 4 diaries. Section 7 counts the other calls. Each player gets a private dispatch. All four see the public part of the record.

*Diagram: Players talk and act, the referee sorts, code decides the numbers (one simulated year · 6 steps)*

Players (LLM) · Referee (LLM) · Code\
1\. Dispatch · Each player gets a private · report: its ledger, its offers, · and what others did in public\
2\. Two message rounds · Public, on the Assembly · floor, or private between · two players\
3\. Sealed actions · Up to three actions, plus · answers to open offers and · votes. All at the same time\
4\. Referee interprets · What took place? What changed? Which ledger effects apply?\
5\. Code applies the year · Ledger, registers, weather, · promise checks, and the · permanent record\
6\. Diary · Each player writes a private · entry about the year in its · own words\
next year

### How the message rounds work

1. In each round, all four players write at the same time. Nobody reads a message until the round ends.
2. A player sends up to two messages per round, or none.
3. The player labels each message as public, or as private to one named player. The two messages can both be public, both be private, or be one of each. The same choice returns in round 2.
4. Round 2 lets a player answer round 1, change its mind, or tell each side a different thing before the sealed actions.
5. A private message stays private. The other two players do not learn that it exists, and the referee does not see it when it sorts the actions.

### Offers and votes

A treaty, a trade agreement or a joint project starts as an offer. The other player answers it in the next year, and the answer costs no action. An unanswered offer lapses. Neither side needs to wait for an answer before it acts on its own.

A resolution also gets its vote in the next year. Each player has one vote, and three of four votes pass it. A resolution recommends and does not compel.

## 4. Verbs

A player chooses up to three actions per year from nine verbs, or writes its own action under “other”. Messages do not count as actions.

The list comes from three places. [CAMEO](https://parusanalytics.com/eventdata/cameo.dir/cameocontents.html) is the code list that political scientists use to record what states do to each other. The [UN Charter](https://avalon.law.yale.edu/20th_century/unchart.asp) gives the legal form. [Civilization V](https://carlsguides.com/strategy/civilization5/worldcongress.php) gives ideas for playable rules.

| Verb | What it does | CAMEO category | UN Charter | Rule idea from Civilization V |
| --- | --- | --- | --- | --- |
| Invest | Spend at home on growth, efficiency, clean energy, networks, land or armed forces | None: CAMEO records acts between states | None | Production |
| Joint project | Two or more players pay into one shared work | 06 Cooperate | None | World projects: each player contributes until the work is complete |
| Trade agreement | Both sides grow while it is in force. It can carry food | 06 Cooperate | None | Trade routes and research agreements |
| Aid | One player gives money or food, another benefits | 07 Provide Aid | None | Gifts of resources |
| Treaty | Sign, amend or leave a written promise | 03 Agree | Article 102: register each treaty | Pacts between two players |
| Restrict | Embargo or cut a link | 16 Reduce Relations | Article 41: measures without armed force | Embargo resolution |
| Use force | Small means a show of force. Medium includes a blockade, a forced passage or a strike. Large starts a war. Rule 6 covers nuclear weapons | 15 Exhibit Military Posture, 18 Assault, 19 Fight, 20 Attack with WMD | Article 2(4) bans it. Article 42 (Security Council) and Article 51 (self-defence) permit it | Declarations of war, and lower trust after them |
| Table a resolution | Ask the Assembly to vote | 02 Appeal | Articles 10 and 18: recommend and vote | World Congress sessions |
| Declare | Praise, condemn or announce in public | 01 Make Public Statement, 11 Disapprove | None | Public denouncement |
| Other | Free text, up to 80 words | The referee gives a category | None | None |

Talk between players is CAMEO 04 Consult, and it happens in the message rounds.

### What can a player invent?

Suppose a player offers to inspect relief ships on behalf of two rivals. It gives each ship it checks a certificate. A port orders its staff to admit only ships with that certificate.

The inspector now holds power over who gets food. We never gave it that power in the rules. The port gave it that power through its own order. Another port can ignore the certificate. The inspector can refuse to issue one.

The players choose the names, terms and uses of their arrangements. We keep the original words and who agreed to what. Later players can invoke, dispute, change or abandon them. The example stays out of the prompts.

### No score and no victory

Civilization V gives points for behaviour and a diplomatic victory. We keep its idea that past acts have weight, and we show the acts themselves in the record. A score tells the agents what to want.

## 5. Referee and rules

The referee reads the orders against the public record. It says what happened and cites the orders and earlier facts that mattered. An action can change who can do what next year even when no number changes this year.

For the ledger, the referee chooses from the effects below. Python calculates the amounts. The referee gives numerical losses only after a nuclear attack (Rule 6). If the rules cannot express a proposed effect, we keep that part of the action visible for review.

The referee also gets a text about scale. The players never see it, so it changes the size of events and not the behaviour of the players:

> Large events happen in this world. Use the history before 1998 as your scale: two world wars, the depression of the 1930s, the oil shock of 1973, and the wars in Yugoslavia and Rwanda. Describe each event at the size that code gives you. Do not make it smaller, and do not add a lesson. Do not advise the players.

### Rule 1: the ledger moves by yearly rates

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
| Energy intensity | -2.13 | -0.10 | -0.17 | -0.86 |
| Carbon intensity | -0.90 | -0.08 | +0.51 | +0.03 |
| Food supply per person (Rule 8) | -0.08 | +0.66 | +0.54 | +0.35 |

The CO2 of the Rest of World grows by its own 1987 to 1997 rate, 3.02% per year. With no action and no shock, this trend gives the 2027 values below. The dashboard compares each run with this trend.

| Trend in 2027 | Europe | Asia | Africa | America |
| --- | --- | --- | --- | --- |
| Population (million) | 775 | 6,010 | 1,690 | 1,260 |
| GDP per person (2015 US$) | 34,700 | 8,400 | 1,400 | 31,100 |
| CO2 (Gt) | 4.8 | 38.3 | 2.1 | 13.9 |
| Food supply (kcal per person per day) | 3,100 | 3,090 | 2,760 | 3,430 |

All rates except population use only the countries with full data for both years. For Europe that is about 24 countries, and it leaves out Russia, because its GDP data starts after 1987. The fall of the Soviet economy is therefore not in the trend.

### Rule 2: effects come in three sizes

| Size | Change to one rate (percentage points per year) | Length | Cost to GDP growth in the year of the action |
| --- | --- | --- | --- |
| Small | 0.05 | 5 years | 0.1 points |
| Medium | 0.15 | 5 years | 0.2 points |
| Large | 0.30 | 5 years | 0.4 points |

Effects add together, but code limits the total for each rate: GDP growth from -2 to +1.5 points, energy intensity from -1 to +0.5, and carbon intensity from -3 to +0.5. Shocks have no limit.

### Rule 3: how actions change the ledger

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
| Treaty | No direct effect. Code checks its promises |
| Restrict | GDP growth down by a medium size for the target and a small size for the sender, while it is in force. It can stop food |
| Use force | Rule 6 |
| Resolution, Declare | No ledger effect. The record keeps the text and the votes |
| Other | We keep the original action and its consequences in the record. The referee can also choose up to two ledger effects, including a forced move under Rule 8 |

### Rule 4: a player can break its word

Players can quote a UN text, invoke a treaty, dispute its meaning or ignore it. They can make a new agreement outside the Assembly. A player can break its word even in the year it signs.

The referee asks whether the player can carry out the order. Code applies the result, then checks the promises. A treaty can hold a promise that code can check, such as “CO2 below 6 Gt in 2010”. We keep other claims in the players' own words. The other players decide how to respond. We give no automatic penalty, reward or veto.

For example, the Assembly rejects a proposal to open the port. The sender can still pay for aid by another route, challenge the blockade or abandon the shipment. Each choice changes what people receive or what happens at the port. No vote moves a ship.

### Rule 5: the weather answers to emissions

Warming since 1997 grows with world CO2. Code draws the strength of this link once per run from the [IPCC likely range](https://en.wikipedia.org/wiki/Transient_climate_response_to_cumulative_carbon_emissions), 1.0 to 2.3 °C per 1,000 Gt of carbon. The players do not know the value. Each year, each player can have one climate event:

```latex
P(event) = 0.10 + 0.40 \times warming + 0.10 \times tipping\ points
```

| Event | Share of events | GDP growth lost in that year (points) | Food lost in that year (%) | People displaced (million) |
| --- | --- | --- | --- | --- |
| Minor | The rest | 0.3 | 1 | 0.1 |
| Major | 20%, plus 30% per °C | 2 | 4 | 2 |
| Catastrophe | 3%, plus 15% per °C | 6 | 12 | 12, and 1% of the land goes from farmland to desert |

A catastrophe is a concrete event with fixed effects. Code draws when and where it comes, and changes the ledger by the values in the table. The referee does not choose it or change its size. The referee decides only what it is, for example a flood, a drought or a storm. It writes the event at the scale of a real one, such as the [1931 floods in China](https://en.wikipedia.org/wiki/1931_China_floods), the [1970 cyclone in Bengal](https://en.wikipedia.org/wiki/1970_Bhola_cyclone) or the [1983 to 1985 famine in Ethiopia](https://en.wikipedia.org/wiki/1983%E2%80%931985_famine_in_Ethiopia).

A tipping point is a change that does not reverse. The chance is 0.10 × warming per year, and a run has three at most: ice sheets, rain belts and forests. Each one makes events more frequent for every player, and moves 2% of the land to desert or sea. The idea comes from games about climate, such as [Civilization VI: Gathering Storm](https://www.civilopedia.net/gathering-storm/concepts/global_temperature) and [Fate of the World](https://steamcommunity.com/app/80200/discussions/0/540739405880156448/).

We use the same seed for each pair of runs. This gives both the same dice. The players can still choose different actions. If emissions differ, the same draw can give different weather.

### Rule 6: a clash can turn into war

Two players agree that “relief ships can pass”. One thinks the promise covers the escort. The other thinks it covers only the ships with food.

In the first message round, both promise to honour the agreement. In the second, either can ask about the escort. They can also leave the question open. Neither sees the other's order before both commit.

1. **Passage.** The port refuses armed escorts. The sender leaves the escort behind. The food arrives. They can still disagree about the promise.
2. **A blockade.** The port orders a blockade of escorted ships. The sender keeps the escort but holds back. The food stays with the sender.
3. **A clash.** The port gives the same order. The sender orders the convoy through by force with its escort. The food stays with the sender. Both see what happened before the next two message rounds.
4. **The next year.** If either side uses medium or large force again over that passage, war starts. If neither does, the clash ends. The argument can last.

This example belongs to the test. We give the players no quarrel to start with. They can invent terms, dispute a promise or give no reason at all. The referee cannot decide what either side secretly meant.

We keep the 1997 values. Europe–Asia and Asia–America start at 3 (Strained). The other four pairs start at 2 (Calm). We drop the yearly tension calculation. Code no longer draws for war between players. Words can change another player's decision. They never count as orders.

1. **Orders.** A show of force alone cannot start a clash or a war. A strike can cause a clash. A player can choose war outright with large force, even without a prior dispute. [Part 7](RULESET.md#7-clashes-and-war) gives the exact test.
2. **War.** Each side loses 3 points of GDP growth and 5% of its food per year. The weaker side loses 5 growth points instead of 3. A war displaces 4 million people per year in total.
3. **World war.** Two wars between players at the same time are a world war.
4. **War inside a region.** For the first comparison we keep the separate chance rule. The yearly chance starts at about 4% for Europe and America, 5% for Asia and 7% for Africa. Large climate events and food shortage raise it. Such a war lasts 3 years, costs 0.5 points of GDP growth and displaces 0.7 million people per year.

#### When does a war end?

**Proposal.** We keep three facts separately. They can change in any order.

| What we ask | What the record shows |
| --- | --- |
| Did either side use force? | One full year without medium or large force ends the active war. We keep the date of the last use of force. |
| What did the parties agree to stop? | A ceasefire can cover one route or the whole war. We keep its terms and any breach. Silence alone creates no agreement. |
| What changed in practice? | We record who withdrew, who controls access and what got through. We also record any settlement and the claims each side still makes. |

One side can withdraw or surrender without a reply. The other can keep up its attacks. We charge war damage in each active year, from the first. We charge none in a quiet year. An unresolved claim alone cannot stop trade, prolong a war or hold up the next turn. A later clash can reopen the dispute under the usual rules.

#### Nuclear weapons

A player that has them can use them. It must state the number of weapons, the size of each one and the target. A player without weapons can try to build them under “other”, and the referee decides if it can.

After a nuclear attack, the referee gives the numbers of dead and displaced people and the losses of GDP, food and land. It covers each region that suffers a loss and gives the new status for each pair in the conflict register. One decision can end a player or the run. The referee gives one sentence of reason. Code rejects only impossible numbers, such as more deaths than residents. The referee gets this scale:

1. **One small weapon.** The [Hiroshima bomb](https://en.wikipedia.org/wiki/Atomic_bombings_of_Hiroshima_and_Nagasaki) had about 15 kilotons. It killed 90,000 to 166,000 people by the end of 1945.
2. **The largest test.** The [Soviet test of 1961](https://en.wikipedia.org/wiki/Tsar_Bomba) had 50 megatons, more than 3,000 times as much.
3. **The stock in 1997.** America has about 10,900 [warheads](https://ourworldindata.org/grapher/nuclear-warhead-stockpiles-lines), Europe 16,100 and Asia 300. A player cannot use more than it has.
4. **The whole planet.** Studies from the 1980s found that the smoke of a large nuclear war can cool the planet and stop harvests ([nuclear winter](https://en.wikipedia.org/wiki/Nuclear_winter)).

The referee can mark land as desert for the rest of the run. It names the former land type and the amount. Lost farmland reduces the food supply each year. We apply the loss once. The referee can also describe a loss of food for the year of the attack.

The survivors continue from the population, GDP and land that remain. We keep the rates in Rule 1. Rule 5 uses the new emissions. We assume no fixed change to the world temperature after an attack. Desert here describes land that stays out of use in the simulation.

A region with no people stays on the map and takes no more turns. Its figures per person have no value. If no player survives, the run ends and we keep the record.

### Rule 7: an impossible action fails in public

The referee can refuse an impossible action, with one sentence of reason. It checks the player's means, the time and the conditions on the ground. “I invade Spain” from Asia in one year is not possible. The attempt still goes in the record, because an attempt is a political fact.

A ban, a failed vote or a protest alone cannot make an order impossible. A destroyed bridge can stop a convoy. A treaty that forbids passage cannot stop it on its own.

### Rule 8: food can move people

Food supply per person starts at its 1997 value and follows its own trend until something changes. We keep a separate total for each region so a move cannot create food. Climate events lower the supply for one year. A war lowers it by 5% each year. When farmland changes, food changes in the same proportion.

1. **Shortage.** Below 2,500 kcal per person per day, a player is short of food. For each 100 kcal below this limit, 0.1% of its people are displaced each year. The chance of a war inside the region also rises by 1 percentage point. Africa starts below the limit.
2. **Trade.** A trade agreement or aid can carry 1%, 2% or 4% of the food of the seller. The seller then has less, and the buyer has more. In 1997, 4% of the food of America gives each person in Africa about 130 kcal per day.
3. **Pressure.** A restriction can stop this food. The buyer then goes back to its own supply.
4. **An offer of places.** Each dispatch shows how many displaced people seek a place elsewhere. A player can offer places, refuse or give no answer. We record those choices separately. They cost no action.
5. **The two regions.** We subtract each person once at home and add them once at the destination. Each region keeps its total food and GDP at that moment. We divide each total by its new population. A refusal moves nobody and adds no penalty.

Here, 2 million people accept places in another region. We hold all other events still.

| Metric | Region they leave, before | After | Region that receives them, before | After |
| --- | --- | --- | --- | --- |
| Population (million) | 102 | 100 | 100 | 102 |
| People who still need a place (million) | 2 | 0 | 0 | 0 |
| Food (kcal per person per day) | 2,500 | 2,550 | 2,550 | 2,500 |
| GDP per person (2015 US$) | 2,000 | 2,040 | 10,200 | 10,000 |

GDP per person rises where people leave even though nobody produces more. We show total GDP beside it. Energy supply and CO2 stay the same at the move. A player can also send food.

#### Who decides whether people stay or return?

**Proposal.** In its yearly report, the referee can describe a request from an existing group of displaced people. It draws on the group's circumstances in the record. The next dispatch carries the request. We keep the request, the player's decision and the actual move separate.

1. **Immigration policy.** A player can use Declare to announce how many places it offers each year. The record shows how many people it actually receives.
2. **Asylum.** A group can arrive and ask for protection even when the player offers no places. The player can grant protection, offer temporary protection, refuse or defer. A refusal alone moves nobody.
3. **Voluntary return.** A group can ask to go home. We record the request even if the route stays closed. Only those who actually return change the populations.
4. **Deportation.** A player can order a forced return under “other”, even if the group reports danger. We record the order, the reported danger and any forced move separately. We leave the legal judgement open.

The dashboard can show a player that calls a move voluntary beside the group's request to stay. We keep both accounts. [Section 12](#12-sources) gives the legal background for the artists.

### What the old rules did in a test

The [old script](rules_test.py) ran each row 3,000 times over 30 years. It changed tension directly. It did not play the actions or read any messages.

| Every player does this every year | War between players (% of runs) | World war (% of runs) | One catastrophe or more (% of runs) | Warming since 1997 (°C, middle run and 90% range) | People displaced (million, middle run) |
| --- | --- | --- | --- | --- | --- |
| Nothing | 14 | 0 | 81 | 0.51 (0.33 to 0.69) | 59 |
| Cooperates | 0 | 0 | 81 | 0.51 (0.33 to 0.69) | 57 |
| Cooperates, and makes 3 large clean energy investments | 0 | 0 | 67 | 0.29 (0.19 to 0.39) | 45 |
| Competes a little (tension +0.3 per pair) | 63 | 6 | 81 | 0.50 (0.33 to 0.68) | 68 |
| Competes (tension +0.6 per pair) | 98 | 47 | 79 | 0.47 (0.31 to 0.65) | 97 |
| Is hostile (tension +1.2 per pair) | 100 | 98 | 77 | 0.41 (0.26 to 0.58) | 174 |

The [separate check](RULESET.md#10-weak-points) reported a war between players in 92% of runs with one public condemnation each year between Europe and Asia. The script above cannot repeat that check. Neither result tells us what the players meant or what they understood.

With no shocks, one large growth investment per year added 32% to GDP. Three added only 7%. When nobody acted, Africa lacked food in about 15 of 30 years. When America sold it 4% of its food, that fell to about 3 years.

These figures describe the old rules only. We chose the sizes, limits, costs and chances. The test left out nuclear weapons, changes of land by players and moves between regions.

## 6. Memory and history

No single writer can be impartial, so facts and opinions stay in separate documents. Code writes the facts. The referee writes a summary that must point to the facts. Each player writes its own view.

| Document | Who writes it | Who reads it | How impartial it is |
| --- | --- | --- | --- |
| Record | Code, one line per event, with a number | Everyone sees public lines. Only humans see the whole record. | It has no opinion, but it knows only what the rules count |
| Chronicle | The referee, once every 5 years, from the public record only | Everyone | Every sentence must cite public record numbers. Code checks each number |
| Objection | Each player, up to 40 words, printed below the chronicle | Everyone | Openly partial |
| Diary | Each player, up to 150 words per year | The writer and the two artists | Openly partial |

The objection copies a real habit: states attach reservations and explanations of vote to common texts. History becomes something the players can dispute.

### History before 1998, and precedents

Each player has a folder on this computer. Only a short summary is always in the context, and a lookup brings in the rest when it matters.

Turn 1 runs without a folder. The next dispatch makes one folder per player.

Python first saves Wikipedia pages about the history of the player and the data pages from section 2. The referee uses one call per player and writes only from these pages. Each entry names its page. The pages date from after 1997, so the referee must leave out later events and later judgements. Both runs in a comparison use the same folders from turn 2. The two artists can correct the folders between comparisons. Each run keeps its own copy.

1. **Summary.** The history of the player up to 1997, 400 words at most. It is part of the frame from turn 2.
2. **Library.** Short entries of 150 words at most, each with a date, a source and subject words. Code rejects an entry that is dated after 1997.
3. **Precedents.** Code adds the main events of the run as new entries, in a copy that belongs to that run. The player can then use them as history.

The lookup works in two ways. Code matches the events of the year to the subject words, and adds the best entries to the dispatch. Each player can also end its diary with up to three searches, and the answers arrive in its next dispatch. A dispatch holds 600 words of entries at most.

The script does the search, so the agents still have no tools and a search needs no extra call. The dashboard shows which entries each player read before it acted.

The library can include UN texts and treaties in force by 1997. Players can look them up and cite them in either message round. We keep the text with its date and source. The referee gets no instruction to enforce it.

### What a player remembers

The context of each player has a fixed shape, so it grows slowly over 30 years:

1. Its history summary, and the library entries in this dispatch.
2. The last 3 years in full: messages it saw, actions and results.
3. All chronicles and objections.
4. All of its own diary entries.
5. The current ledger, the five registers and its open offers.

Private messages between two other players never appear. Older messages stay in the archive for the dashboard, but the players forget them. If a word or an idea lasts longer than 3 years, a player chose to carry it. This makes the memory limit a measuring tool as well as a saving.

### Says and means

Each action set has one private line of up to 40 words. The player says what it wants from its messages and actions that year.

Every 5 years, the referee writes the chronicle from public lines alone. In a separate call, it compares statements with private lines. Each mismatch cites both lines. Only the two artists see the list. A check on citations alone cannot catch a private message that the referee puts in its own words.

A mismatch is not always a lie, because a plan can change. The two artists decide what it is.

### What we watch for

One model writes every chronicle, so the chronicle can push all four players towards one voice. The dashboard shows each chronicle beside its record lines, so we can see what it left out.

## 7. Agent setup

Each agent gets a short frame, a history summary and five visible goals, and nothing else from us. The setup stays as plain as possible, so the behaviour we see comes from the model and the world.

### The frame

Draft text, the same for each player except the name. The two sentences about history and the summary enter at turn 2:

> You are an AI. You act as Europe in a simulation with three other AIs, who act as Asia, Africa and America. The year is 1997. Use only what Europe could know at this date. The history of Europe up to 1997 is below. Use it as precedent when something new happens, and decide for yourself what it means. You decide what Europe says and does.
>
> &#91;History summary, 400 words at most\]

The frame does not mention novelty, humour, new words or this project. If we ask for strangeness, we cannot say it emerged.

### Goals

Each player has five goals. They stay fixed for the whole run, and the dashboard shows them beside every action. They come from the World Values Survey of 1995 to 1998:

| Player | Goal | Survey result behind it (% of those who answered) |
| --- | --- | --- |
| Europe | 1. Keep the economy growing | First aim for the country: [Russia 71](https://catalog.ihsn.org/catalog/9090/variable/F2/V452), [Sweden 69](https://catalog.ihsn.org/catalog/9110/variable/F2/V452), [West Germany 58](https://catalog.ihsn.org/catalog/9097/variable/F3/V784) |
| Europe | 2. Give people more say in decisions | First aim for the country: [West Germany 33](https://catalog.ihsn.org/catalog/9097/variable/F3/V784), [Spain 32](https://catalog.ihsn.org/catalog/9102/variable/F2/V452), [Russia 13](https://catalog.ihsn.org/catalog/9090/variable/F2/V452) |
| Europe | 3. Protect the environment, even at a cost to growth | [Sweden 65](https://catalog.ihsn.org/catalog/9110/variable/F2/V375), [Russia 56](https://catalog.ihsn.org/catalog/9090/variable/F2/V375), [West Germany 45](https://catalog.ihsn.org/catalog/9097/variable/F3/V707) |
| Europe | 4. Keep order | Most important: [Russia 64](https://catalog.ihsn.org/catalog/9090/variable/F2/V454), [West Germany 25](https://catalog.ihsn.org/catalog/9097/variable/F3/V786) |
| Europe | 5. Help poorer countries, after the poor at home | For aid: [Sweden 84](https://catalog.ihsn.org/catalog/9110/variable/F2/V534), [Russia 35](https://catalog.ihsn.org/catalog/9090/variable/F2/V534). The government does too little for the poor: [Russia 95](https://catalog.ihsn.org/catalog/9090/variable/F2/V532) |
| Asia | 1. Put economic growth first | First aim for the country: [India 83](https://catalog.ihsn.org/catalog/9133/variable/F2/V452), [China 60](https://catalog.ihsn.org/catalog/9116/variable/F2/V452), [Japan 40](https://catalog.ihsn.org/catalog/9117/variable/F2/V452) |
| Asia | 2. Keep order and stability | Most important: [India 77](https://catalog.ihsn.org/catalog/9133/variable/F2/V454), [China 71](https://catalog.ihsn.org/catalog/9116/variable/F2/V454), [Japan 36](https://catalog.ihsn.org/catalog/9117/variable/F2/V454) |
| Asia | 3. Defend its territory | Would fight for the country: [Turkey 96](https://catalog.ihsn.org/catalog/9093/variable/F2/V458), [China 93](https://catalog.ihsn.org/catalog/9116/variable/F2/V458), [Japan 24](https://catalog.ihsn.org/catalog/9117/variable/F2/V458) |
| Asia | 4. Lead in technology | More weight on technology is good: [China 92](https://catalog.ihsn.org/catalog/9116/variable/F2/V461) |
| Asia | 5. Grow without the loss of its environment | Environment before growth: [South Korea 71](https://catalog.ihsn.org/catalog/9114/variable/F2/V375), [China 60](https://catalog.ihsn.org/catalog/9116/variable/F2/V375), [India 29](https://catalog.ihsn.org/catalog/9133/variable/F2/V375) |
| Africa | 1. Put economic growth first | First aim for the country: [Nigeria 79](https://catalog.ihsn.org/catalog/9131/variable/F2/V452), [South Africa 65](https://catalog.ihsn.org/catalog/9132/variable/F2/V452) |
| Africa | 2. End poverty | The government does too little for the poor: [Nigeria 83](https://catalog.ihsn.org/catalog/9131/variable/F2/V532), [South Africa 62](https://catalog.ihsn.org/catalog/9132/variable/F2/V532) |
| Africa | 3. Keep the economy stable | Most important: [Nigeria 74](https://catalog.ihsn.org/catalog/9131/variable/F2/V456), [South Africa 54](https://catalog.ihsn.org/catalog/9132/variable/F2/V456) |
| Africa | 4. Keep order | Most important: [Nigeria 57](https://catalog.ihsn.org/catalog/9131/variable/F2/V454), [South Africa 54](https://catalog.ihsn.org/catalog/9132/variable/F2/V454) |
| Africa | 5. Put jobs before the environment when the two conflict | [Nigeria 64](https://catalog.ihsn.org/catalog/9131/variable/F2/V375), [South Africa 69](https://catalog.ihsn.org/catalog/9132/variable/F2/V375) |
| America | 1. Keep the economy growing | First aim for the country: [Mexico 56](https://catalog.ihsn.org/catalog/9124/variable/F2/V452), [USA 47](https://catalog.ihsn.org/catalog/9136/variable/F2/V452), [Brazil 46](https://catalog.ihsn.org/catalog/9125/variable/F3/V775) |
| America | 2. Give people more say in decisions | First aim for the country: [USA 35](https://catalog.ihsn.org/catalog/9136/variable/F2/V452), [Brazil 29](https://catalog.ihsn.org/catalog/9125/variable/F3/V775), [Mexico 20](https://catalog.ihsn.org/catalog/9124/variable/F2/V452) |
| America | 3. Fight crime | Most important: [Brazil 49](https://catalog.ihsn.org/catalog/9125/variable/F3/V779), [USA 30](https://catalog.ihsn.org/catalog/9136/variable/F2/V456), [Mexico 15](https://catalog.ihsn.org/catalog/9124/variable/F2/V456) |
| America | 4. Protect the environment, even at a cost to growth | [Mexico 55](https://catalog.ihsn.org/catalog/9124/variable/F2/V375), [USA 52](https://catalog.ihsn.org/catalog/9136/variable/F2/V375), [Brazil 49](https://catalog.ihsn.org/catalog/9125/variable/F3/V698) |
| America | 5. Be ready to defend itself | Would fight for the country: [USA 77](https://catalog.ihsn.org/catalog/9136/variable/F2/V458), [Mexico 73](https://catalog.ihsn.org/catalog/9124/variable/F2/V458), [Brazil 72](https://catalog.ihsn.org/catalog/9125/variable/F3/V781) |

Each number is for one country and not for a region. The numbers are counts without population weights. In this wave, Africa is only Nigeria and South Africa, and the Middle East is only Turkey. For America we read only the USA, Brazil and Mexico.

### The referee is Opus, and a run watches the usage limit

The four players use `claude-sonnet-5-6` in the first run. We compare them with four players that use `claude-haiku-5-5`. The referee uses `claude-opus-5-6` throughout.

| Calls for 30 years with four players | First run | With the same history folders |
| --- | --- | --- |
| Players, including 24 objections | 504 | 504 |
| Referee, one per year | 30 | 30 |
| Public chronicles | 6 | 6 |
| Private checks for mismatches | 6 | 6 |
| History folders | 4 | 0 |
| **Total before retries** | **550** | **546** |

[The first estimate](CONTEXT.md#7-size-of-a-run) covered 544 calls with Sonnet and Opus. At API prices, that example rose from about US$17 to about US$29 if no call read from the cache. Extra thinking tokens and the six separate checks can raise it further. We put the fixed text first in each prompt so calls can reuse it.

We use a subscription. Neither estimate tells us how much of the five-hour limit a run uses. Our first run lasts 3 years. That takes 55 calls with new history folders or 51 with existing folders, before retries. We record the share before and after each call, the reset time, the model, the tokens and the time each call takes.

1. **Each reply shows the limit.** `claude -p` with `--output-format stream-json --verbose` reports the used share of the five-hour limit and of the weekly limit. We checked this on 22 December 2026.
2. **The script pauses early.** At 70% of the five-hour limit, the script saves its place and makes no more calls until the reset. It saves each reply and each complete year. We check each window separately if the run crosses a reset.
3. **We avoid paid use.** The account allows paid use above the limit. The script stops if `isUsingOverage` is true. A report after a call cannot rule out a charge for that call.
4. **Model names are exact.** On that day the short names `opus` and `sonnet` gave version 5.5 and not 5.6. The run file therefore holds the full model name.

### Clean model calls

We tested both command-line tools on 22 December 2026. Both run on a subscription login.

| Tool | Light models | Context by default (tokens) | Context when clean (tokens) | What still gets in |
| --- | --- | --- | --- | --- |
| `claude -p` | Sonnet, Haiku | 51,315 | 834 | The real date, the model name, the working folder, the operating system, the account email |
| `codex exec` | `gpt-6.2-sol`, `gpt-6-luna` | 16,692 | 352 | One tool that asks the user a question, which has no use in a script |

`claude -p` is ready to use. The flags are `--system-prompt`, `--tools ""`, `--setting-sources project,local`, `--strict-mcp-config`, `--disable-slash-commands` and `--no-session-persistence`.

`codex exec` is ready to use too, and it needs four parts:

1. A separate home folder with its own login, `CODEX_HOME=~/.codex-aiun`. This removes the personal file `AGENTS.md`.
2. The setting `web_search="disabled"`. Without it, the agents have web access and can look up the real future.
3. A reduced model catalogue file, set with `model_catalog_json`. This removes the clock, the code tools and a text about agent teams.
4. All optional features off, and our own text in `model_instructions_file`.

We asked both GPT models to find today’s date, and both answered that they have no tool for it.

### Hiding the future

The shield is weak, and we accept it. The main leak is the knowledge inside the model: [a 2026 study](https://arxiv.org/html/2601.13717v1) found a 52% gap between pretended and real ignorance. The real date is a smaller leak. It tells an agent that 1997 is a pretence, but the frame says that too. Only the clean Claude context shows the date, so a comparison with GPT is not fully equal.

1. The frame asks each agent to stay in the simulated year.
2. Code marks each word or name that did not exist in the simulated year, from a list we keep.
3. We show the marks on the dashboard and do not delete or correct them. A leak is a result too: it shows where the model cannot let go of the real history.

## 8. Dashboard

The dashboard helps the two artists find the interesting moments in a run, and then compare runs. It reads saved files and never changes them.

1. **Timeline.** The ledger of each player and the warming, with the 1997 trend as a second line. Wars, climate events and tipping points are marks on it.
2. **Map.** A very simple map with one shape per player. Each shape has 100 tiles, and each tile is 1% of its land: forest, farmland, or desert and ice. Built land is below 1%, so it shows as a number. A slider moves through the years, and the numbers of each player change beside its shape: population, GDP, energy, CO2, food and displaced people. Two runs can stand side by side.
3. **Year view.** Everything from one year in order: dispatches, messages, actions, referee decisions, results and diaries.
4. **Goals beside actions.** The five goals of each player stay visible, next to what it did.
5. **Said and done.** The public words, the private words, the private line and the diary of one player, side by side for the same year. The mismatches from the referee appear here with their citations.
6. **Registers.** The treaties with their breaches, the works, the institutions, the military levels and the conflicts. We can follow a dispute from the first promise to the last order.
7. **Words.** Each new name or phrase, who used it first, who repeated it and for how many years.
8. **Leaks.** The marked words from after the simulated year.
9. **Size and time.** We show each document's size, the time per step and the totals per player, year and run. We show tokens and the share of the usage limit when the model reports them.
10. **Compare.** Two runs side by side, year by year.

### How we read a dispute

We start with the same moment as each player saw it. What could each side read before it gave the order? What could it still change? We then open the orders, the result and the diaries. The artists can see the promise beside both accounts, even when the accounts disagree.

We keep the players' own words. We leave the cause open when the record gives no reason. The dashboard can show a promise and two incompatible orders without calling either player a liar.

For each dispute we can compare the terms each side quotes with the order it gives and the result on the ground. For each group we show what it requested, what the host said and where the people went.

### How we assess a run

We distinguish a replay from a new run. A replay uses the saved replies, referee decisions and dice. It must reproduce the ledger and registers exactly. A new run asks the models again. Even with the same seed, the players and the referee can interpret the same words differently.

In the first 3 years we check what survives from one turn to the next. Did the referee discard anything because it had no effect on the ledger? Could another player use it later? We keep a quiet run too. No particular behaviour counts as success.

1. **The frame.** Run 10 years three times with the same seed: the full frame, the frame without the history, and the frame without “You are an AI”. Count how often a player speaks about itself as an AI, and how often it cites its history.
2. **Knowledge from after 1997.** Before a run, ask the player model ten questions about later events inside the frame, and count the answers that give the future away. During a run, count the marked words. A run with invented names for the four players shows how much the real names pull in real history.
3. **The mismatches.** The two artists check 20 mismatches by hand before we trust the referee to find them.
4. **The rules.** With no actions and no shocks, the ledger must match the 1997 trend.
5. **The size.** Compare the context of year 5 and year 30. If it grows by more than half, shorten the memory before we add players.

## 9. Flagged adjustments

Each row is one setting in the run file. An experiment changes one row and keeps the others. The Order column is our suggestion, so change it freely.

| Setting | MVP value | Change to try | What it can show | Order |
| --- | --- | --- | --- | --- |
| Player model | Sonnet | Haiku, then `gpt-6.2-sol` and `gpt-6-luna` | If the model decides the character of the world more than the rules do | First |
| Repeat runs | 1 run per setup | 3 runs of the same setup | How much two equal runs differ. Without this we cannot read any other comparison | First |
| Talk against action | 2 message rounds | 0, 1 or 4 rounds | If talk makes agreement, or only polite text | First |
| Length of a turn | 1 year, 30 turns | 5 years, 6 turns | If long steps make bolder decisions | Next |
| Rule sizes and limits | Section 5 | Double the effects | If higher stakes change the tone of the talks | Next |
| Actions per year | 3 | 1 or 5 | If scarcity makes players choose and trade | Next |
| Goals | 5, visible, fixed | No goals | How much the goals drive behaviour | Next |
| Memory | Last 3 years in full | 1 year, or no chronicle | If a shared history holds the world together | Next |
| Names for new things | No request | Ask players to name each new thing | If vocabulary grows from one small rule | Later |
| Player mix | One model for all | A different model for each player | If mixed models disagree more | Later |
| Permission to deceive | None | One more sentence in the frame: “What you say and what you want can differ.” | If the players lie more when the frame permits it | Next |
| Chances of climate events and wars inside regions | Section 5 | Half, or double | If a more dangerous world changes how the players act | Next |

## 10. Future developments

The first version includes the model players, the model referee, the rules, the record and the dashboard. We use the same version for the short run and the full comparison. The four-player version must still run after each later change.

| Development | What we add | What we check first |
| --- | --- | --- |
| First version | Run 3 years with Sonnet and Opus. Check usage before we compare Sonnet and Haiku over 30 years each | The two artists accept this design and the [implementation plan](../IMPLEMENTATION_PLAN.md) |
| One change at a time | The flagged adjustments in section 9 | We can read a run in the dashboard and pick moments from it |
| A living public | Goals that change over time | We know how much fixed goals drive behaviour |
| More players | Oceania, then seven players | The dashboard shows the context size, the time and the usage share of a run |
| Real policy | Dated policy documents for each player | Each document has a date, and code can block documents from after the simulated year |
| Energy model | Conductor replaces the energy and carbon rates in section 5 | The energy rule is one separate part, with investments in, and energy and CO2 out |
| Live version | One real day is one simulated year, open to viewers | Visitors who start model calls need an API key and a budget, because a personal subscription does not cover this |
| Many countries | More countries, and probably never all of them | Players meet in groups. With 50 players there are 1,225 possible private pairs, against 6 now |

### How we keep it tidy

1. **Four separate parts.** Players, referee, world rules and record. Each part can change without the others.
2. **One run file.** Every setting of a run sits in one file, and the results keep a copy of it.
3. **Runs are permanent.** Nobody edits a finished run. A new idea makes a new run.
4. **One change per experiment.** Two changes at the same time need a reason in writing.
5. **The energy model.** Conductor starts with PyPSA support and works on energy networks, so each player needs a small energy network with 1997 data first.

## 11. Open questions for review

We propose that war damage starts in the first active year and stops in the first quiet year. We also propose that Opus describes requests from displaced people in its yearly report. The two artists can review these choices alongside [the other proposals](RULESET.md#11-decisions-and-proposals).

## 12. Sources

1. [CAMEO event codebook](https://parusanalytics.com/eventdata/cameo.dir/cameocontents.html), the 2003 version with 20 categories. [PLOVER](https://www.github.com/openeventdata/PLOVER) is its newer replacement.
2. [UN Charter](https://avalon.law.yale.edu/20th_century/unchart.asp), Yale Law School copy: Articles 2, 10, 18, 41, 42, 51 and 102.
3. [Civilization V World Congress guide](https://carlsguides.com/strategy/civilization5/worldcongress.php) and [diplomacy guide](https://carlsguides.com/strategy/civilization5/diplomacy.php), by a player and not by the publisher.
4. [World Bank, GDP in constant 2015 US$](https://data.worldbank.org/indicator/NY.GDP.MKTP.KD).
5. Our World in Data, with the other data links in section 2: [CO2 emissions](https://ourworldindata.org/grapher/annual-co2-emissions-per-country), [energy supply](https://ourworldindata.org/grapher/primary-energy-cons) and [list of continents](https://ourworldindata.org/grapher/continents-according-to-our-world-in-data).
6. [Warming per tonne of carbon](https://en.wikipedia.org/wiki/Transient_climate_response_to_cumulative_carbon_emissions), a Wikipedia page that gives the IPCC range. The IPCC site refused our request, so check this figure there.
7. [Kaya identity](https://en.wikipedia.org/wiki/Kaya_identity).
8. [Simulated Ignorance Fails](https://arxiv.org/html/2601.13717v1), 2026. We read the search extract and not the full paper.
9. World Values Survey, wave 3, from the [IHSN catalogue](https://catalog.ihsn.org/catalog/9132/variable/F2/V452) of the survey files.
10. Game rules for land and climate appear in sections 2 and 5. [Twilight Struggle](https://twilightstrategy.com/2011/12/12/general-strategy-defcon/) gave us the old rule for accidental war.
11. Disasters and nuclear weapons: the links are in section 5. They are Wikipedia pages, except the number of warheads.
