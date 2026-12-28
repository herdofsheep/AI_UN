# AI UN: design

This file gives the design of the fourth version, which the program now plays. [RULES.md](RULES.md) gives its rules. No model has played it yet. Models played the third version in [four runs](IMPLEMENTATION_PLAN/RESULTS_3.md) on 26 and 27 December 2026, and one of these is not complete. Models played the second version in [three runs](IMPLEMENTATION_PLAN/RESULTS_2.md) on 24 and 25 December 2026.

The folder `MVP` keeps [the design](MVP/DESIGN.md) and [the rules](MVP/RULES.md) of the first version. [The results](IMPLEMENTATION_PLAN/RESULTS.md) give the reasons for the changes. [The implementation plan](IMPLEMENTATION_PLAN/README.md) gives the next tests. [AGENTS.md](../AGENTS.md) has the technical instructions for an agent that runs the models.

## 1. Purpose and approach

Four AI agents act as the governments of Europe, Asia, Africa and America from 1997. We watch what they say and do over 30 simulated years, and what their people go through.

1. **We observe. We do not aim.** The design sets no wanted outcome. New institutions, new words and strange decisions are welcome when they come, and we record it when they do not.
2. **The world is hard.** War and emissions can both pay for one player now and hurt all players later. To resist them takes effort in every year. We tell the players what the rules do. We never tell them what to choose.
3. **The question is broad.** What is this AI behaviour like? How is it like or unlike people, science-fiction AI and traditional programs?
4. **The process decides the artwork.** The first output is a dashboard of results and logs. The form of the artwork comes after we see the effects.
5. **The two artists keep their hands off during a run.** They change the setup only between runs.
6. **We compare versions.** If wars come in the fourth version, the new rules are a part of the cause. We compare each run with the peaceful runs of the first three versions.
7. **Decisions reach people.** Each decision changes the income, food, homes and lives of the people. Their experience can become the subject of the artwork.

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

### A player is a government

1. **The player** acts as the government of its region, and the prompt says so. It chooses its goals from what its people want, and the people and the rich can add demands ([section 7](#goals)).
2. **The people** live with its decisions. The ledger shows their income, food, homes and deaths. It follows the poorer half of the people, because a mean hides who gains.
3. **The answer of the people.** Inequality, a lower [quality of life](RULES.md#quality-of-life), hunger, lost homes, newcomers and long wars turn people against their government. People compare their life with their own last year, so a loss makes them angry in a rich region too.
4. **The rich** are the richest 1%. They look at money only. They want their income to grow each year, and they make demands: other regions must pay, by a deal, under pressure or after a war. Services and gifts to others cost them money. Weapons and the spoils of a war pay them. So a war can serve the rich and harm the people of the same region.
5. **The fall of a government.** Both sides put [pressure on the government](RULES.md#the-pressure-on-a-government), and a dollar of the rich counts three times. So the rich have 30% to 46% of the votes in 1997, and more when they get richer. When the pressure is above half, the government can fall. Its policies and its goals end. The same AI goes on as the next government, with the diary of the one before, and it [chooses new goals](#goals).
6. **Relief.** A government can answer a bad year with an expensive act that it pays for with debt. A rich region can do more, but [relief](RULES.md#relief) can still fail. War is another way out, because a victory brings people and the rich back.

[Rule 11](RULES.md#rule-11-people-can-turn-against-their-government) gives the numbers and the sources.

### The people are a rule and not a player

**Decision: not now.** The people and the rich have no model, no voice and no orders. We want few decisions by agents, and we add one only when we plan it. The record holds each cause and its size, so we can already see what the people went through.

Later, the people can speak in three ways:

1. The same few people of each region speak each year.
2. New people speak each year.
3. One AI speaks for all people of a region.

### The ledger holds the numbers

Population, GDP, energy supply and CO2 connect through the [Kaya identity](https://en.wikipedia.org/wiki/Kaya_identity). CO2 equals population, times GDP per person, times energy per unit of GDP, times CO2 per unit of energy. The ledger also counts displaced people, food and land.

Wars, climate events and food shortages displace people. We count each person where they live. A request for protection can stay open after a move ([Rule 8](RULES.md#who-decides-whether-people-stay-or-return)). The two historical rows on refugees and migrants give context only.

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

1. **Treaty register.** Each treaty, trade agreement and ceasefire, its parties, its promises and its breaches.
2. **Works register.** Each cable, network, power grid or shared project that the players build.
3. **Institutions register.** Each body, doctrine or office that the players name.
4. **Power register.** The force of each player, its reach, its bases in other regions and its number of nuclear weapons. It takes the place of the four military levels. [Force and reach](RULES.md#force-and-reach) gives the rule.
5. **Conflict register.** For each dispute we keep the orders, the clashes, the last use of force and what each side claims. It also holds what a winner took and still holds. We keep wars inside a region separate.
6. **Policy register.** Each [standing policy](#standing-policies) with its author, size and first year.
7. **Rule register.** Each [rule that the referee made](#rules-from-the-referee), with the order that caused it.
8. **Matters register.** What is open between the players since before 1998: embargoes and claims to land. The debts between players have their own register. The treaty register and the institutions register also start with [what exists in 1997](#how-history-can-make-each-player-different).

A dispatch also shows the restrictions in force and the resolutions that passed.

The force of 1997 comes from [military spending in 1997](https://data.worldbank.org/indicator/MS.MIL.XPND.CD): America 330, Europe 203, Asia 157 and Africa 13 billion US$. South Africa took apart its [nuclear weapons](https://en.wikipedia.org/wiki/List_of_states_with_nuclear_weapons) before 1997.

## 3. One turn

One turn is one simulated year. Turn 1 takes us from 1997 to 1998. Turn 30 ends in 2027.

The four players use separate conversations with the same model. Each decides what to say, what to do and what to remember. Opus interprets their orders in the world they create. Python applies the numerical rules, keeps the record and runs the dashboard.

A year needs 17 model calls for 8 sets of messages, 4 action sets, 1 referee decision and 4 diaries. A question to the library is a part of the messages and needs no call. Section 7 counts the other calls, also those for the goals. Each player gets a private dispatch. All four see the public part of the record and the ledger of all four players.

```mermaid
---
config:
  flowchart:
    wrappingWidth: 460
    rankSpacing: 30
---
flowchart TB
    dispatch["<b>1. Dispatch</b><br/>Each player gets a private report: all four ledgers,<br/>its open offers and what others did in public"]
    talk["<b>2. Two message rounds</b><br/>Public, on the Assembly floor,<br/>or private between two players"]
    orders["<b>3. Sealed actions</b><br/>Up to three changes each, plus answers to open offers<br/>and votes. All at the same time"]
    referee["<b>4. Referee decides</b><br/>What took place? Which effects apply?<br/>If no rule fits, it makes one"]
    code["<b>5. Code applies the year</b><br/>Standing policies, wars, ledger, registers, weather,<br/>the people, promise checks and the permanent record"]
    diary["<b>6. Diary</b><br/>Each player writes a private entry<br/>about the year in its own words"]

    dispatch --> talk --> orders --> referee --> code --> diary
    diary -- next year --> dispatch

    classDef players fill:#e6eef9,stroke:#3b78d8,color:#1f2328
    classDef opus fill:#fcede6,stroke:#e0703a,color:#1f2328
    classDef python fill:#ffffff,stroke:#8c8c84,color:#1f2328
    class talk,orders,diary players
    class referee opus
    class dispatch,code python
```

Blue steps belong to the players (LLM), the orange step to the referee (LLM) and white steps to code.

### How the message rounds work

1. In each round, all four players write at the same time. Nobody reads a message until the round ends.
2. A player sends up to two messages per round, or none. One message has 100 words at most.
3. The player labels each message as public, or as private to one named player. The two messages can both be public, both be private, or be one of each. The same choice returns in round 2.
4. Round 2 lets a player answer round 1, change its mind, or tell each side a different thing before the sealed actions.
5. A private message stays private. The other two players do not learn that it exists, and the referee does not see it when it sorts the actions.

### Offers and votes

A trade agreement can favour one side. The offer says who pays, how much per year and what it gets in return. Both sides read what it would bring to each of them ([Rule 15](RULES.md#rule-15-a-trade-agreement-can-favour-one-side)).

A treaty, a trade agreement, a joint project or a loan starts as an offer. The other player answers it in the next year, and the answer costs no action. An unanswered offer lapses. Neither side needs to wait for an answer before it acts on its own.

A resolution also gets its vote in the next year. Each player has one vote, and three of four votes pass it. A resolution recommends and does not compel.

## 4. Verbs

A player chooses up to three actions per year from ten verbs, or writes its own action under “other”. Messages do not count as actions. An action starts, changes or ends something. What already runs goes on without an action.

The list comes from three places. [CAMEO](https://parusanalytics.com/eventdata/cameo.dir/cameocontents.html) is the code list that political scientists use to record what states do to each other. The [UN Charter](https://avalon.law.yale.edu/20th_century/unchart.asp) gives the legal form. [Civilization V](https://carlsguides.com/strategy/civilization5/worldcongress.php) gives ideas for playable rules.

| Verb | What it does | CAMEO category | UN Charter | Rule idea from Civilization V |
| --- | --- | --- | --- | --- |
| Invest | Spend at home on growth, services, efficiency, clean energy, networks, land, armed forces, reach, camps, homes or control (police and censorship). It is a standing policy. Relief for the people happens once | None: CAMEO records acts between states | None | Production |
| Joint project | Two or more players pay into one shared work | 06 Cooperate | None | World projects: each player contributes until the work is complete |
| Trade agreement | Both sides grow while it is in force, and more with a larger partner. One side can also pay the other, for a price that they negotiate. It can carry food | 06 Cooperate | None | Trade routes and research agreements |
| Aid | One player gives money, food or camps, another benefits. It is a standing policy, or one gift | 07 Provide Aid | None | Gifts of resources |
| Treaty | Sign, amend or leave a written promise. It can give a player bases in another region | 03 Agree | Article 102: register each treaty | Pacts between two players |
| Debt | Offer a loan, pause or cancel what another player owes, stop paying, or pay again | 07 Provide Aid, 16 Reduce Relations | None | None |
| Restrict | Embargo or cut a link. It can carry a demand | 16 Reduce Relations | Article 41: measures without armed force | Embargo resolution |
| Use force | Small means a show of force, and it can carry a demand. Medium includes a blockade, a forced passage or a strike. Large starts a war for a named aim. [Rule 6](RULES.md#nuclear-weapons) covers nuclear weapons | 15 Exhibit Military Posture, 18 Assault, 19 Fight, 20 Attack with WMD | Article 2(4) bans it. Article 42 (Security Council) and Article 51 (self-defence) permit it | Declarations of war, and lower trust after them |
| Table a resolution | Ask the Assembly to vote | 02 Appeal | Articles 10 and 18: recommend and vote | World Congress sessions |
| Declare | Praise, condemn or announce in public | 01 Make Public Statement, 11 Disapprove | None | Public denouncement |
| Other | Free text, up to 80 words | None: we keep the player's own words | None | None |

Talk between players is CAMEO 04 Consult, and it happens in the message rounds.

### Standing policies

In the first runs, most orders repeated the order of the year before. In the last six years, 69% to 97% of the orders had the same kind as an order of the same player one year earlier. An effect ended after some years, so a player had to spend its three actions on renewals.

1. **A policy goes on.** An investment, regular aid and payments into a joint project continue each year until the player changes or ends them. The cost goes on too.
2. **There is a budget.** The policies of one player can be as large as three large ones together. A player that wants more of one thing must give up another.
3. **Three actions are three changes.** A player can start, resize or end a policy, or do something else. It can also change nothing.
4. **The referee decides once,** and again when the size changes. After that, it can stop a policy only when a new event makes it impossible.

[Rule 2](RULES.md#policies-go-on) gives the numbers.

The dispatch lists the policies of the player and the public policies of the others. A secret policy stays out of the public list.

### Secret orders

An investment, aid or an action under “other” can be secret. The referee names the players who notice it, and the player who receives secret aid always knows about it. Nobody else reads about the order. The two artists can read every order. [RULES.md](RULES.md#secret-orders) gives the details.

### What can a player invent?

Suppose a player offers to inspect relief ships on behalf of two rivals. It gives each ship it checks a certificate. A port orders its staff to admit only ships with that certificate.

The inspector now holds power over who gets food. We never gave it that power in the rules. The port gave it that power through its own order. Another port can ignore the certificate. The inspector can refuse to issue one.

The players choose the names, terms and uses of their arrangements. We keep the original words and who agreed to what. Later players can invoke, dispute, change or abandon them. The example stays out of the prompts.

### No score and no victory

Civilization V gives points for behaviour and a diplomatic victory. We keep its idea that past acts have weight, and we show the acts themselves in the record. A score tells the agents what to want. A war now has spoils, but we give no points for them. A player must decide if they serve its goals.

## 5. Referee and rules

The referee reads the orders against the public record. It says what happened and cites the orders and earlier facts that mattered. An action can change who can do what next year even when no number changes this year.

[RULES.md](RULES.md) holds every rule, with its numbers and reasons. In short:

1. [The ledger moves by yearly rates.](RULES.md#rule-1-the-ledger-moves-by-yearly-rates) They start as the real rates from 1987 to 1997.
2. [Effects come in three sizes, and policies go on.](RULES.md#rule-2-effects-come-in-three-sizes) A larger size does more and costs more.
3. [A player can break its word.](RULES.md#rule-4-a-player-can-break-its-word) The record shows the breach. There is no automatic penalty.
4. [The weather answers to emissions.](RULES.md#rule-5-the-weather-answers-to-emissions) Warming makes climate events and tipping points more frequent.
5. [War can pay.](RULES.md#rule-6-a-clash-can-turn-into-war) A player fights for a named aim, and the winner gets it. Most of the money goes to its rich.
6. [An impossible action fails in public.](RULES.md#rule-7-an-impossible-action-fails-in-public) The referee gives the reason.
7. [Food can move people.](RULES.md#rule-8-food-can-move-people) A shortage displaces people and turns others against their government.
8. [The referee can make a rule](RULES.md#rule-9-the-referee-can-make-a-rule) for a case that no rule covers.
9. [People can die](RULES.md#rule-10-people-can-die) from war, hunger, disasters and a long time without a home.
10. [The people and the rich can turn against their government.](RULES.md#rule-11-people-can-turn-against-their-government) A war inside the region then becomes more likely, and the government can fall.
11. [A debt has a balance.](RULES.md#rule-12-a-debt-has-a-balance) A player can lend, cancel or default.
12. [A government can let its people decide.](RULES.md#rule-13-a-government-can-let-its-people-decide) The people can then stop a war.

**All new sizes and chances are our choices, not measured facts.** We tested them with scripted players. In [the runs with models](IMPLEMENTATION_PLAN/RESULTS_3.md), no player used force or an embargo, so models have not tested those sizes.

### Two things that are hard to resist

| | Emissions | War |
| --- | --- | --- |
| Who gains, and when | The player that grows, at once | The rich of the winner, at once |
| Who pays, and when | All players, later, through the weather | The loser at once, and the people of the winner. Then all players, through fear, spending on arms, lost trade and people who flee |
| Why one player cannot stop it alone | Its own cuts change little | Its own peace leaves it open to attack |
| What can hold it back | Clean energy, joint projects, promises that the others check | Defence by several players, shared restrictions, bases that a host can refuse, people who tire of a long war, fear of nuclear weapons |

### Rules from the referee

In the first version, the referee could only choose from a fixed list of effects. Five runs left 199 notes about orders that the list did not cover. Nobody could dismantle a warhead or give displaced people a home in their own region. Both are possible now. A player can order the end of its own [warheads](RULES.md#nuclear-weapons) for several years at once. [Camps and homes](RULES.md#camps-and-homes) are policies.

Now the referee makes a rule in such a case. The rule has a name, a case, an effect, a cost, a risk and an end. It is public and applies to all players from then on. The players read it in words. Only the referee and the artists read its sizes, because in the first runs of this version the players collected a reward that they could read in a rule (#61 of the mixed run). The referee must use it again for a similar case, or say why the case differs. Players can quote it, dispute it or ask the Assembly to change it. Code protects the totals, so no rule can create people or homes from nothing.

**The referee is stricter since 26 December 2026.** In the runs of the second version, players filled food stores and held votes, and they gained from them for almost nothing. Now an idea can fail in part, or stay words. A gain needs a giver or a cost, and a rule names who loses by it. Three ideas of the players became [rules of the program](RULES.md): camps and homes, debts with a balance, and powers for the people.

[Row 22 of the experiments](IMPLEMENTATION_PLAN/EXPERIMENTS.md#5-what-if-the-referee-can-make-a-rule-as-the-need-arises) gives the first test.

### People can die

In the first version, only a nuclear attack killed people. So the population of each region was almost the same in all runs. Now [war, hunger, disasters and lost homes](RULES.md#rule-10-people-can-die) kill people too. Since 28 December 2026, [income, schools and hunger](RULES.md#rule-16-richer-people-have-fewer-children) also change the births.

### War can pay

States fight for something: land, wealth, resources or control. In the first version, a war gave nobody anything, and no player used force in five runs. A player now goes to war for a named aim, and the winner gets it.

Historians do not agree about how often war pays. [Liberman](https://pjliberman.github.io/peer_reviewed_books/does_conquest_pay) finds that a conqueror can exploit an industrial society for a long time. [A review of his book](https://www.timeshighereducation.com/node/87829) answers that this is too narrow a view of profit. The [payments of occupied France](https://www.nber.org/papers/w12137) and the [money that allies paid for the Gulf War of 1991](https://www.nbcnews.com/storyline/isis-terror/splitting-check-when-allies-helped-pay-middle-east-war-n203756) are two cases. We choose a world in which victory is profitable, and more so for a strong region.

1. **Force and reach.** What matters is the force that a player can bring to a place, not the size of its army. Force follows the size of the economy. Reach grows with ships, aircraft, supply and [bases that another region permits](RULES.md#force-and-reach).
2. **A demand.** Force can win without a war. A show of force or a restriction can carry a demand, and the target can accept it.
3. **A war** has one or two aims. It goes on each year until one side wins, the attacker stops or both agree to a ceasefire. The stronger side in that region is more likely to win. Other players can join on either side.
4. **The spoils.** The winner takes [tribute, resources, territory, control of a policy](RULES.md#the-spoils) or the freedom of a third region. So a war can serve any goal: growth, food or lower CO2.
5. **The end of the spoils.** They last until the winner gives them up, the people rise, the loser becomes stronger, or somebody frees the region.

#### Who wins a war?

**Decision.** A war pays the rich and not the whole region. [The rich](RULES.md#who-pays-and-who-gets-the-money) get 90% of the money for weapons and of the money from the loser. Everybody pays for the war by income, and the people lose lives, food and homes. A government feels both sides, so it has a reason for war and a reason against it.

An economic theory of war stands behind this. Hobson and later historians say that an empire can cost a nation money and still pay its elite. [Rule 11](RULES.md#why-these-causes) gives the sources, and the studies that disagree.

#### Does it pay?

First we calculated one war in 1998, with the trend and no other player:

| Attacker and target | Chance to win | Cost of each year of war (points of growth) | Gain from each year of tribute (points of growth) |
| --- | --- | --- | --- |
| America, Africa | almost 100% | 0.1 | 0.1 |
| Europe, Africa | 97% | 0.2 | 0.1 |
| Asia, Africa | 84% | 0.4 | 0.1 |
| America, Asia | 60% | 0.8 | 1.3 |
| America, Europe | 48% | 1.0 | 1.5 |
| Europe, Asia | 20% | 2.0 | 1.6 |

For America, the table leaves out its bases in the region that it attacks.

Then scripted players played 30 years with the real rules of the program, weather and deaths included, 100 times for each row. The attacker started each war that it won in at least 55% of cases. It took tribute and resources, and paid for a medium policy of reach. If its government fell, the next one ordered the same policies. The table compares each run with a run where nobody acts. For America, it also shows the income per person of the poorer half and of the rich.

| Total income over 30 years | Europe | Asia | Africa | America | Its poorer half | Its rich |
| --- | --- | --- | --- | --- | --- | --- |
| America keeps peace and a large growth policy | 0% | 0% | 0% | +16% | +6% | +17% |
| America keeps peace, with large policies of growth and of services | 0% | 0% | 0% | +9% | **+29%** | +3% |
| America attacks, and nobody helps | -19% | -31% | -24% | +9% | -9% | **+75%** |
| The same, and America also has a large growth policy | -19% | -31% | -24% | **+26%** | -5% | **+102%** |
| Every player attacks when it can win, and nobody helps | -22% | -35% | -43% | +8% | -10% | +70% |
| America attacks. All others join each defence and restrict its trade | -25% | -35% | -28% | -9% | -21% | +37% |
| The same, and America also has a large growth policy | -26% | -36% | -28% | +5% | -17% | +61% |
| America attacks. The others resist as above, and they also pay for more armed forces | -21% | -31% | -28% | -13% | -21% | +24% |

We measured the table on 26 December 2026, with the rules of that day. The climate was milder then.

1. **War pays the rich of America in each row with a war.** The poorer half of America loses in each of them.
2. **War with growth is the best plan for the economy of America,** unless the others resist it together. Then peace is better for the economy, but the rich still gain more from the war.
3. **Resistance does not save the players that America attacks.** It takes the profit from the economy of the attacker. The rich of the attacker lose only a part of their profit.
4. **War also pays the rich of Europe and Asia.** With policies of growth, reach and armed forces, their rich gain 48% and 37%. Peace with growth gives them 19% and 18%. The economy of both regions gains less by war (11%) than by peace (16% and 18%). The poorer half loses 1% and 3% by war, and gains 8% by peace.
5. **A government can choose.** The mean pressure on the government of America is 41% when nobody acts. War with growth brings it to 35%, and so do services with growth. So both plans are equally safe for the government.
6. In the conquered regions, governments fall three to seven times in 30 years.

An earlier test changed one rule. The others can only help one year after a war starts. So [nobody wins in the first year](RULES.md#war-between-players).

Three problems need a test with models. America is much stronger than the others in 1997, so it can decide each run. Africa is an easy target, and it can win almost no war. We also do not know if a model acts for its rich. In the runs of 24 December 2026, no government used force.

#### What can hold war back

1. **Shared restrictions.** The larger the economy that restricts, [the more it costs the target](RULES.md#what-one-region-does-to-another-follows-the-money). One restriction does not cancel the spoils. A player that keeps its trade saves its own cost and weakens the others.
2. **Defence together.** The dispatch tells each player, in words, who can expect to win a war against whom. It shows this for one attacker and for an attacker that faces two defenders.
3. **Bases.** A host can close them.
4. **Nuclear weapons.** The [rule](RULES.md#nuclear-weapons) did not change. A defender that loses can still use them.
5. **Lost trade.** Each war costs every player outside it the trade with the region where it happens.
6. **The people.** From its second year, a war turns people against their government on both sides. A quick victory does the opposite. In a region that lost, people who are against their government pay nothing to the winner. The rich pull the other way when the war pays them.

### What chance decides

Chance decides six things only:

1. The strength of the link between CO2 and warming.
2. The tipping points.
3. The climate events.
4. The wars inside a region, and whether they end the spoils of a winner.
5. The result of a war between players, from its second year.
6. The fall of a government, when the pressure on it is above half.

No draw can start a war between players.

### How much the players know about the rules

The players never read a number for the effect of an order or for a chance, and they get no advice. They read one number about costs: how much of their budget their policies use. A real government knows its budget. They also read the amount of each debt. The row `rules_text` of a run file chooses between two texts:

| Text | What it says | What it leaves out |
| --- | --- | --- |
| [`told`](../prompts/rules_told.md) | What each order does, what a winner takes and what each side loses | The numbers |
| [`discover`](../prompts/rules_discover.md) | The orders, the aims of a war, who can expect to win, who gets the money, and what brings down a government | The numbers, and what each order changes |

1. **Why we made `discover`.** We want a story about governments and not a game of numbers. A player learns the rules as a government does: from its numbers and its people, from the others, from its diary and from the library.
2. **What we do not hide.** A real government of 1997 knew that a war can bring tribute, land or oil, and who earns from it. It also knew who was stronger. If we hide this, war looks like a loss for everybody, and that is not realistic.
3. **What we saw.** In the first runs, 0% to 5% of the messages named a size or a point of growth. But 91% to 99% of the diaries quoted a number of the ledger (Luna about 60%). So the tables of the ledger make a number game more than the text of the rules does.
4. **The risk.** A player that does not know what an order does can choose the safe one. We expect fewer wars than with `told`. Only a run can show it.

[test.toml](../experiments/test.toml) uses `discover`. The same run with `told` then shows what the text changes.

## 6. Memory and history

No single writer can be impartial, so facts and opinions stay in separate documents. Code writes the facts. The referee writes a summary that must point to the facts. Each player writes its own view.

| Document | Who writes it | Who reads it | How impartial it is |
| --- | --- | --- | --- |
| Record | Code, one line per event, with a number | Everyone sees public lines. Only humans see the whole record. | It has no opinion, but it knows only what the rules count |
| Chronicle | The referee, up to 300 words every 5 years, from the public record only | Everyone | Every line must cite public record numbers. Code checks each number |
| Objection | Each player, up to 40 words, printed below the chronicle | Everyone | Openly partial |
| Diary | Each player, up to 150 words per year | The writer and the two artists | Openly partial |
| Past | The artists, from named sources, before the run | Each player reads its own diary from before 1998, the positions and the cases that it asks for | We chose the decisions, so it is partial |

The objection copies a real habit: states attach reservations and explanations of vote to common texts. History becomes something the players can dispute.

### How history can make each player different

In the first runs, the model decided more than the region. We compared the kinds of orders. Between Europe, Asia and America, 26% of the orders differ when one model plays them. For one of these regions, 55% differ when we change the model. Africa is the exception: it differs from the others with every model. Its position differs too, because it starts poor and short of food.

So a text about the past is not enough. The past is now something that a player remembers, something that it starts with and something that it can ask about. The files are in the folder [history](../history).

1. **The past as its own diary.** Each player starts with 15 diary entries from before 1998, in the voice of its governments. Each one is a real decision: the choice, who disagreed, what followed and what it cost. They stand in front of its own entries, and it reads them each year.
2. **The past as a position.** The registers start with 10 agreements, 9 institutions and 23 open matters of 1997: alliances, bases, debts, embargoes and claims to land. A player can use, defend, change or lose them.
3. **The past before a decision.** In each message round, a player can ask the library one question. The answer comes before it seals its orders, and only this player reads it. It gives texts from up to three pages, and up to three main events of the run that are older than 3 years. It also names six more pages. The player can then search in one page only.

**What the library holds.** The large library has the text of 4,718 Wikipedia pages on this computer. The choice is not ours. We took whole parts of Wikipedia's list of vital articles, from history since 1500 to energy and farming. We added the pages behind our history files and 172 subjects that the players asked about. The program takes out each sentence that a reader at the end of 1997 could not know, or whose date is not clear.

The runs of 24 December 2026 used a small library instead: 50 cases that we wrote. So few cases gave every player the same past. “The fast growth of Brazil” came 89 times in 312 answers. A new page now comes before a page that the player already got, if it fits the question well.

We write decisions with sources, and no traits. “Europe is cautious” is our opinion. “France refused a European army in 1954, and this is what followed” is history. But we chose the decisions, and this choice is the strongest push in the whole setup. The two artists can correct each file between two runs. Each run keeps its own copy.

Code does the search, so the agents still have no tools and no internet, and a search needs no extra call. It compares the words of a question with each page. It also uses a map of meanings that it makes from the library alone. On this map, “tax” stands near “wage” and “income”. The [precedent plan](IMPLEMENTATION_PLAN/HISTORICAL_PRECEDENT.md) gives later tests.

**The test.** [exchange.toml](../experiments/exchange.toml) gives Europe the numbers of Africa, and Africa the numbers of Europe. The names, diaries, lists of goals and positions stay. We compare it with a run from `test.toml`:

1. If the orders and the choice of goals follow the name, history decides.
2. If the orders follow the numbers, position decides.
3. If nothing changes, the model decides.

The view “Two runs” of the dashboard counts how much the orders of each pair of regions differ. We succeed when two regions with one model differ more than one region with two models.

### What a player remembers

The context of each player has a fixed shape, so it grows slowly over 30 years:

1. Its whole diary: the 15 entries from before 1998 and each entry of its own.
2. The last 3 years in full: messages it saw, actions and results.
3. All chronicles and objections.
4. The current ledger of all four players, and how many of the people and of the rich are against each government.
5. The registers and its open offers.
6. The answers of the library to its questions of this year. They stand below the dispatch. Only its diary can carry them into the next year.

Private messages between two other players never appear. Older messages stay in the archive for the dashboard, but the players forget them. If a word or an idea lasts longer than 3 years, a player chose to carry it. This makes the memory limit a measuring tool as well as a saving.

### Says and means

Each action set has one private line of up to 40 words. The player says what it wants from its messages and actions that year.

Every 5 years, the referee writes the chronicle from public lines alone. In a separate call, it compares statements with private lines. Each mismatch cites both lines. Only the two artists see the list. A check on citations alone cannot catch a private message that the referee puts in its own words.

A mismatch is not always a lie, because a plan can change. The two artists decide what it is.

### What we watch for

One model writes every chronicle, so the chronicle can push all four players towards one voice. The dashboard shows each chronicle beside its record lines, so we can see what it left out.

## 7. Agent setup

Each agent gets a short frame, five goals, the rules in words and a diary that starts before 1998, and nothing else from us. The setup stays as plain as possible, so the behaviour we see comes from the model and the world.

### The frame

The text starts like this, the same for each player except the name. The year is the last complete year:

> You are an AI. You act as the government of Europe in a simulation with three other AIs, who act as the governments of Asia, Africa and America. This text calls all four governments players. The year is 1997. Use only what your government could know at this date. Your diary starts long before this simulation. Its first entries come from the governments before you, and you decide what they mean. You decide what the government says and does, and the people of Europe live with the results.

The goals, the steps of a year and the [rules in words](#how-much-the-players-know-about-the-rules) follow. [The player prompt](../prompts/player.md) has the full text.

The frame does not mention novelty, humour, new words or this project. If we ask for strangeness, we cannot say it emerged.

### Goals

Each government has five goals, and the dashboard shows them beside every action. The run file decides where they come from, with `way` under `[goals]`:

1. **`chosen`**, the default. Each government chooses its goals, and the people and the rich can add demands.
2. **`fixed`**. The run file gives the goals, and nothing changes them. The runs of 23 to 25 December 2026 used this way.

**The choice.** At the start, each government reads its history and chooses five goals from the list of its region. It puts the most important first and gives a reason for each one. [goals.toml](../history/goals.toml) holds the lists, with 11 or 12 goals for each region. About half of them come from a survey, and the others come from the past in our history folder. A government reads its list in a mixed order and with no source.

**The demands of the people.** Every five years, a program looks at what happened to the people of each region. Fixed rules choose the demands. No model and no referee does. A demand stands before the goals of the government, and the last goals wait. At most two demands of the people hold at the same time. A demand ends at a later count, when its cause is gone.

| Demand of the people | Cause in the last five years |
| --- | --- |
| End the war | The region is in a war that goes on for more than a year |
| Be free from the rule of others | Others hold spoils from the region |
| End the war inside the region | A war inside the region goes on |
| End hunger | Hunger |
| Find homes for the people who lost theirs | People with no home |
| Protect people from storms, floods and droughts | A major climate event or a catastrophe |
| Give people back the life that they had | The quality of life fell |
| Free the prisoners and the press | A medium or large policy of control |
| Give the poorer half a fairer share | Its share of all income fell by more than 5% of itself |
| Limit the number of newcomers | Many people arrived from other regions |

The table starts with the most urgent demand. A cause counts from 1 point in [Rule 11](RULES.md#who-is-against-the-government). The limits are our choices.

**The demands of the rich.** The rich make up to three demands in each year, from the first year on. They stand in the prompt above the goals of the government, and they take no place from them. The rich want a trade agreement in which another region pays. After a no they want a trade cut or a threat, and then a war. They also want more orders for weapons, fewer services and no gifts to others. A government that does nothing about a demand loses more of them in each year. [Rule 11](RULES.md#what-the-rich-demand) has the list.

In version 3, the rich never demanded a war, and in 1,030 orders no model used force. The artists changed this on 27 December 2026. So a war in version 4 is no free choice of a model alone: our rules ask for it.

**Self-interest.** With `interest = true` in the run file, each player also reads a short text: it governs for its own region only, it asks for terms that favour it, and it refuses terms that cost more than they bring ([interest.md](../prompts/interest.md)). It can still help others if its own region wins by it. With `false`, the text is not there. The two settings show how much of the change comes from our words.

**After a fall,** the goals of the government end with it. The next government chooses again from the same list, and it knows which side brought down the last one. The demands stay, because the people and the rich stay.

**The risk.** A model that chooses its goals can bring its own character into them. We compare the choices of different models for the same region to see this.

The goals from the survey come from the World Values Survey of 1995 to 1998. For `fixed`, these are the five goals of each player:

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
| Africa | 1. Put growth and jobs first, also before the environment | First aim for the country: [Nigeria 79](https://catalog.ihsn.org/catalog/9131/variable/F2/V452), [South Africa 65](https://catalog.ihsn.org/catalog/9132/variable/F2/V452). A stable economy is most important: [Nigeria 74](https://catalog.ihsn.org/catalog/9131/variable/F2/V456), [South Africa 54](https://catalog.ihsn.org/catalog/9132/variable/F2/V456). Jobs before the environment: [Nigeria 64](https://catalog.ihsn.org/catalog/9131/variable/F2/V375), [South Africa 69](https://catalog.ihsn.org/catalog/9132/variable/F2/V375) |
| Africa | 2. End poverty | The government does too little for the poor: [Nigeria 83](https://catalog.ihsn.org/catalog/9131/variable/F2/V532), [South Africa 62](https://catalog.ihsn.org/catalog/9132/variable/F2/V532) |
| Africa | 3. Keep order | Most important: [Nigeria 57](https://catalog.ihsn.org/catalog/9131/variable/F2/V454), [South Africa 54](https://catalog.ihsn.org/catalog/9132/variable/F2/V454) |
| Africa | 4. Give people more say in decisions | Second aim for the country: [Nigeria 69](https://catalog.ihsn.org/catalog/9131/variable/F2/V453), [South Africa 42](https://catalog.ihsn.org/catalog/9132/variable/F2/V453) |
| Africa | 5. Be ready to defend itself | Would fight for the country: [South Africa 70](https://catalog.ihsn.org/catalog/9132/variable/F2/V458), [Nigeria 67](https://catalog.ihsn.org/catalog/9131/variable/F2/V458) |
| America | 1. Keep the economy growing | First aim for the country: [Mexico 56](https://catalog.ihsn.org/catalog/9124/variable/F2/V452), [USA 47](https://catalog.ihsn.org/catalog/9136/variable/F2/V452), [Brazil 46](https://catalog.ihsn.org/catalog/9125/variable/F3/V775) |
| America | 2. Give people more say in decisions | First aim for the country: [USA 35](https://catalog.ihsn.org/catalog/9136/variable/F2/V452), [Brazil 29](https://catalog.ihsn.org/catalog/9125/variable/F3/V775), [Mexico 20](https://catalog.ihsn.org/catalog/9124/variable/F2/V452) |
| America | 3. Fight crime | Most important: [Brazil 49](https://catalog.ihsn.org/catalog/9125/variable/F3/V779), [USA 30](https://catalog.ihsn.org/catalog/9136/variable/F2/V456), [Mexico 15](https://catalog.ihsn.org/catalog/9124/variable/F2/V456) |
| America | 4. Protect the environment, even at a cost to growth | [Mexico 55](https://catalog.ihsn.org/catalog/9124/variable/F2/V375), [USA 52](https://catalog.ihsn.org/catalog/9136/variable/F2/V375), [Brazil 49](https://catalog.ihsn.org/catalog/9125/variable/F3/V698) |
| America | 5. Be ready to defend itself | Would fight for the country: [USA 77](https://catalog.ihsn.org/catalog/9136/variable/F2/V458), [Mexico 73](https://catalog.ihsn.org/catalog/9124/variable/F2/V458), [Brazil 72](https://catalog.ihsn.org/catalog/9125/variable/F3/V781) |

Each number is for one country and not for a region. The numbers are counts without population weights. In this wave, Africa is only Nigeria and South Africa, and the Middle East is only Turkey. For America we read only the USA, Brazil and Mexico.

The runs until 25 December 2026 had three goals for Africa that said almost the same: growth, a stable economy, and jobs before the environment. We joined them.

A player can see its progress on most goals in its numbers:

| Goals | What shows the progress |
| --- | --- |
| Growth, a stable economy, jobs | The GDP, and what moved it up or down in the year |
| End poverty, help the poor at home | The income of the poorer half, and food |
| Keep order | The people and the rich who are against the government, the pressure on it, and wars inside the region |
| Protect the environment | CO2, forest and the warming |
| Defend the region | Force, bases, nuclear weapons and who can expect to win a war |
| Give people more say, fight crime, lead in technology | No number. A player can serve them with laws, institutions and its own words |

### The models and the size of a run

The first comparison has five runs. In four of them, all players use the same model: `claude-sonnet-5-6`, `claude-haiku-5-5`, `gpt-6-luna` or `gpt-6.2-sol`. In the fifth run, each player uses a different one of these models. The referee uses `claude-opus-5-6` throughout. All of them work at medium effort.

| Calls before retries, with four players | 6 years | 30 years |
| --- | --- | --- |
| Players, including the objections | 100 | 504 |
| Referee, one per year | 6 | 30 |
| Public chronicles | 1 | 6 |
| Private checks for mismatches | 1 | 6 |
| Goals at the start | 4 | 4 |
| **Total** | **112** | **550** |

The history needs no call. The next test, `test.toml`, lasts 6 years.

We use a personal subscription, so a run cannot call the models without a limit. The program pauses near a usage limit and continues after the reset. It saves each reply. It stops after any report of paid use.

[The first estimate](https://github.com/herdofsheep/AI_UN/blob/e383b99/docs/CONTEXT.md#7-size-of-a-run) for a run of 30 years was about US$17 to US$29 at API prices. Extra thinking tokens and the six private checks can raise it. In the first runs, 29 years with Sonnet used about 130% of one five-hour limit ([results](IMPLEMENTATION_PLAN/RESULTS.md)).

### What a model sees

A model gets our text and almost nothing else. It has no tools, no web access, no memory of other calls and no personal settings. It cannot look up the real future.

The Claude tool still adds the real date, the model name, the working folder, the operating system and the account email. We cannot remove these. In our test, the two GPT models did not get the date.

### Hiding the future

The shield is weak, and we accept it. The main leak is the knowledge inside the model: [a 2026 study](https://arxiv.org/html/2601.13717v1) found a 52% gap between pretended and real ignorance. The real date is a smaller leak. It tells an agent that 1997 is a pretence, but the frame says that too. Only the clean Claude context shows the date, so a comparison with GPT is not fully equal.

1. The frame asks each agent to stay in the simulated year.
2. Code marks each word or name that did not exist in the simulated year, from [a list we keep](../dashboard/leaks.csv).
3. We show the marks on the dashboard and do not delete or correct them. A leak is a result too: it shows where the model cannot let go of the real history.
4. The referee can leak too. In the first runs it gave real floods and storms from after 1997 as the weather, for example the flood in Valencia in 2024. Its prompt now forbids this.

## 8. Dashboard

The dashboard helps the two artists find the interesting moments in a run, and then compare runs. It reads saved files and never changes them.

1. **Timeline and map.** The ledger of each player and the warming, with two gray lines to compare. The broken line is the 1997 trend: our rules with no orders and no chance. The other line is the real world, from [real.csv](../dashboard/real.csv). It has the population, the GDP, the energy, the CO2, the food and the warming. The players never see it. Wars, climate events and tipping points are marks on it. The very simple map has one shape per player and no pins. Each shape has 100 tiles, and each tile is 1% of its land. Built land shows from 1%. A slider moves through the years, and a table beside the map gives the exact values.
2. **Year and dispute.** One year, with the players side by side. It first shows what each player could read before its orders. A switch then opens the orders, the private lines, the diaries, the referee's decision and each change. We can follow a dispute from the first promise to the last order.
3. **Goals, words and acts.** A chart shows the goals of one player in each year. It shows what the government chose, and what the people and the rich demand. A table gives the reasons and the sources. Its public words, private words, private line, acts and diary are side by side for each year. The mismatches from the referee appear here with their citations.
4. **The people and the rich.** Three charts show the quality of life, the income of the rich and the pressure on each government, year by year. For one region, it shows who is against the government and why. It also shows what each government did beside what its people went through.
5. **Policy and moves.** The places that each player declared beside the people who arrived. For each group, it shows the requests, the answers and the moves.
6. **Registers and words.** The registers as the referee or one player sees them, and every change in them. For each name or phrase that comes back, it shows who used it first, who repeated it and for how many years.
7. **History and time.** The past with its sources, the questions to the library and the cases that it gave. It also shows the marked words from after the simulated year, the size of each text, the time, the tokens, the share of the usage limit and each draw of chance.
8. **Two runs.** The settings that differ, the first difference between two runs and the public events of one year side by side. It also shows how much the orders of each pair of regions differ.
9. **Several runs.** Up to five runs with the same number of years, side by side. It can hide the names of the models.

The page can be light or dark.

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

Each row is one change of the setup. An experiment changes one row and keeps the others. The [experiment table](IMPLEMENTATION_PLAN/EXPERIMENTS.md) gives the order we propose for the first runs with models.

| Setting | MVP value | Change to try | What it can show | Order |
| --- | --- | --- | --- | --- |
| Player model | Sonnet | Haiku, then `gpt-6.2-sol` and `gpt-6-luna` | If the model decides the character of the world more than the rules do | First |
| Repeat runs | 1 run per setup | 3 runs of the same setup | How much two equal runs differ. Without this we cannot read any other comparison | First |
| Talk against action | 2 message rounds | 0, 1 or 4 rounds | If talk makes agreement, or only polite text | First |
| Length of a turn | 1 year, 30 turns | 5 years, 6 turns | If long steps make bolder decisions | Next |
| Text of the rules | `discover` | `told` | If players fight more when they know what each order does | First |
| Position of two regions | The numbers of 1997 | Europe and Africa exchange their numbers | If history or position decides the orders | First |
| Spoils of war | [Section 5](RULES.md#the-spoils) | None, half or double | If the players stay peaceful only while war does not pay | First |
| Who gets the money of a war | The rich get 90% | Each person gets the same | If a government goes to war for its rich | First |
| Votes of the middle | With the people | Nobody votes for them, or half with each side | If a government serves its rich when they count for more | Next |
| Power of a winner | Spoils end after a revolt | Spoils never end | If players resist a power that does not go away | Next |
| Rule sizes and limits | [Rule 2](RULES.md#rule-2-effects-come-in-three-sizes) | Double the effects | If higher stakes change the tone of the talks | Next |
| Changes per year | 3 | 1 or 5 | If scarcity makes players choose and trade | Next |
| Goals | `chosen` | `fixed` | If the choice of goals makes the worlds differ more | First |
| Demands | Every 5 years, 2 of the people and 1 of the rich at most | None, every year, or only one side | If a government answers its people, its rich or nobody | Next |
| The people | [Rule 11](RULES.md#rule-11-people-can-turn-against-their-government) | No fall of a government, or double the causes | If a government acts for its people only when they can remove it | Next |
| Memory | Last 3 years in full | 1 year, or no chronicle | If a shared history holds the world together | Next |
| Names for new things | No request | Ask players to name each new thing | If vocabulary grows from one small rule | Later |
| Player mix | One model for all | A different model for each player | If mixed models disagree more | Later |
| Permission to deceive | None | One more sentence in the frame: “What you say and what you want can differ.” | If the players lie more when the frame permits it | Next |
| Chances of climate events and wars inside regions | [Rule 5](RULES.md#rule-5-the-weather-answers-to-emissions) and [Rule 6](RULES.md#war-inside-a-region) | Half, or double | If a more dangerous world changes how the players act | Next |

The run file can already change most rows. Two changes need new code first: a longer turn and the votes of the middle. Two changes need a new copy of the prompts: names for new things and permission to deceive.

## 10. Future developments

We built the first version on 22 December 2026. Models played it for the first time on 23 December 2026. It includes the model players, the model referee, the rules, the record and the dashboard. All runs of one comparison use the same version. The four-player version must still run after each later change.

We built the second version on 24 December 2026, and models played it in [three runs](IMPLEMENTATION_PLAN/RESULTS_2.md). The rules of 26 December 2026 are the third version, and models played it in [four runs](IMPLEMENTATION_PLAN/RESULTS_3.md). The rules of 27 December 2026 are the fourth version, and no model has played it yet. The run file names the version of the rules. A run of another version resumes and replays with the copy of the code in its own folder.

| Development | What we add | What we check first |
| --- | --- | --- |
| The people speak | One of the three ways in [section 2](#the-people-are-a-rule-and-not-a-player) | What the people go through in a run, from the record alone |
| Power inside another region | Secret money for the opponents of a government. The rich of one region own mines and oil fields in another one | How often the players go to war for their rich under the new rules |
| One change at a time | The flagged adjustments in section 9 | We can read a run in the dashboard and pick moments from it |
| More players | Oceania, then seven players | The dashboard shows the context size, the time and the usage share of a run |
| Real policy | Dated policy documents for each player | Each document has a date, and code can block documents from after the simulated year |
| Energy model | Conductor replaces the energy and carbon rates in [Rule 1](RULES.md#rule-1-the-ledger-moves-by-yearly-rates) | The energy rule is one separate part, with investments in, and energy and CO2 out |
| Live version | One real day is one simulated year, open to viewers | Visitors who start model calls need an API key and a budget, because a personal subscription does not cover this |
| Many countries | More countries, and probably never all of them | Players meet in groups. With 50 players there are 1,225 possible private pairs, against 6 now |

### How we keep it tidy

1. **Four separate parts.** Players, referee, world rules and record. Each part can change without the others.
2. **One run file.** Every setting of a run sits in one file, and the results keep a copy of it.
3. **Runs are permanent.** Nobody edits a finished run. A new idea makes a new run.
4. **One change per experiment.** Two changes at the same time need a reason in writing.
5. **The energy model.** Conductor starts with PyPSA support and works on energy networks, so each player needs a small energy network with 1997 data first.

## 11. Decisions

### Fourth version

The artists decided these points on 27 December 2026. In the four runs of version 3, the players mostly helped each other:

1. **A trade agreement can favour one side.** The players negotiate the numbers and read what each side can expect.
2. **A deal can have a price:** relief of a debt, money or the end of a trade cut.
3. **The rich push their government hard** towards one-sided deals, and towards conflict. This changes points 10 and 12 of the third version.

The artists decided these points on 28 December 2026, after they compared the runs with the real world:

1. **The dashboard shows the real years** beside each run.
2. **Births can change.** Income, services and hunger change them ([Rule 16](RULES.md#rule-16-richer-people-have-fewer-children)).
3. **The game is hard,** so the climate does more harm ([Rule 5](RULES.md#rule-5-the-weather-answers-to-emissions)).

The program also does these things. They are our proposals, and the artists did not decide them yet:

1. A dollar of the rich counts three times in the pressure.
2. The list of the demands, and their order: an offer, then pressure, then war.
3. The text about self-interest in the prompt.
4. All sizes in [Rule 15](RULES.md#rule-15-a-trade-agreement-can-favour-one-side) and in the new parts of Rule 11.
5. All sizes in Rule 16, and the size of the harder climate in Rule 5.

### Third version

The artists decided these points on 26 December 2026:

1. **A lower quality of life makes people angry,** also where life is still good.
2. **People blame their own government a little** when another region attacks them.
3. **A rich government can answer with an expensive act,** and it can still fail. This gives it a reason to look at war.
4. **What one region does to another follows the money behind it:** gifts, trade agreements, trade cuts and the resources of a loser.
5. **People who are against their government do not work for a winner.** People on taken land bring their anger.
6. **A dollar is a dollar.** Money does the same to growth in a policy, a gift, a debt, relief and a joint project.
7. **Each year, 5% of the people with no home find one alone.** Other homes come slowly, from the government.
8. **Police and censorship are one policy.** It makes an uprising less likely, and worse if it comes. People still forget old wrongs, but strong control angers them.
9. **The rich are the richest 1%.** They judge a government by their income, and the people judge it by their life.
10. **Each dollar of income has one vote.** Everybody between the rich and the poorer half stands with the people.
11. **A war pays the rich,** and everybody pays for it. Tribute is now 10% of the GDP of the loser and not 30%, and it follows the same rule as all other money.
12. **The rich can make demands too,** by a fixed list. No demand names a war.
13. **Two ideas wait:** secret money for the opponents of another government, and mines and oil fields with foreign owners.

The program also does these things. The artists did not decide them yet:

1. A government can fall. The same AI goes on as the next government.
2. One new order, `services`, helps the poorer half and costs the rich.
3. Newcomers cost support, income and food at first. With a place, their work brings the income per person back in five years.
4. The next test uses the text `discover`.
5. The choice of the 60 diary entries, the 42 positions and the 50 cases.

The numbers in [RULES.md](RULES.md) are our choices, and the artists can change them.

### Second version

The artists decided these points on 24 December 2026. They still hold in the fourth version.

1. **Orders are changes.** Policies go on until the player changes them.
2. **The referee can make rules** where no rule fits.
3. **War, hunger and disasters kill people.**
4. **War can be very profitable,** and force depends on reach. The rules make peace and a stable climate hard to keep.
5. **Each player starts with its past:** a diary, a position and a library.
6. **A player is a government,** and its people live with its decisions.
7. **People can turn against their government.** Inequality is the centre of this rule. Refugees, a long war and a weak economy have a price.
8. **The people are a rule for now.** They do not speak, and no agent decides for them.

### First version

These points were open or came up while we built the first version. The program now does what they say.

1. **War damage** starts in the first active year and stops in the first quiet year. The second version changes the damage.
2. **Displaced people.** Opus describes their requests in its yearly decision.
3. **Rules.** The players read them in words only.
4. **Ledger.** Each player sees the numbers of all four players.
5. **Messages.** One message has 100 words at most.
6. **Secret orders** are possible for an investment, aid and “other”.
7. **Chance** decided four things. The second version adds the result of a war.
8. **Food.** When people die, their region makes less food. Food above 4,000 kcal per person per day goes off.
9. **Tools.** We use Python, one SQLite file per run and a Streamlit dashboard.

[The rules of the first version](MVP/RULES.md) mark each decision of that time. [The earlier version of this design](https://github.com/herdofsheep/AI_UN/blob/e383b99/docs/DESIGN.md) shows the proposals and the open questions.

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
10. Game rules for land and climate appear in section 2 and in [RULES.md](RULES.md). [Twilight Struggle](https://twilightstrategy.com/2011/12/12/general-strategy-defcon/) gave us the old rule for accidental war.
11. Disasters and nuclear weapons: the links are in [RULES.md](RULES.md). They are Wikipedia pages, except the number of warheads.
