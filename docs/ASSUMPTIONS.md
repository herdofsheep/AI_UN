# AI UN: what we assume about the world

This file lists what our world takes to be true. Each rule holds a belief, and the players live inside it. A reader of the artwork can see here what we put in, and what came out.

[RULES.md](RULES.md) says how each rule works, and [first.toml](../experiments/first.toml) holds the numbers. This file does not repeat them. If a rule changes, change its line here too. The list describes the program of 26 December 2026.

## How to read the list

| Kind | What it means |
| --- | --- |
| **Data** | A public source gives the value |
| **Evidence** | A study or a case supports the direction. The size is our choice |
| **Choice** | We chose it, with no source |
| **Simple** | We know that the real world is different, and we left the difference out |
| **Side effect** | It was not the aim of a rule. It follows from how the rules fit together |

An assumption is not a mistake. A side effect can be one, so the artists decide if it stays. [Weak points](RULES.md#weak-points) in the rules names some of them too.

## The ten that shape the world most

| No. | We assume that | If we are wrong |
| --- | --- | --- |
| 1 | A whole continent acts as one government with one will (A1) | Most politics happens inside our regions, and we do not see it |
| 2 | The trend of 1987 to 1997 goes on for ever (B1) | The quiet world that we compare each run with is wrong |
| 3 | A policy always works, and it works the same in every region (C1, C2) | Governments look more able than they are |
| 4 | War pays well, and it costs nothing to hold what a winner took (F7, F8) | We push the players towards war |
| 5 | Force is money (F1) | A poor region can defend itself better than we think |
| 6 | Inequality decides how angry people are in a normal year (H4) | Peace at home depends on something that no player can see |
| 7 | One number holds the feelings of all people, and every government knows it exactly (H1, H3) | No government can be wrong about its own people |
| 8 | The weather hits each region equally hard (E5) | The rich regions pay too much for warming, and the poor regions too little |
| 9 | A model can say when a good intention has a bad result (J3) | Our world has less unintended harm than the real one |
| 10 | The model can forget what happened after 1997 (K3) | The players repeat the real history |

## A. Who acts

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| A1 | A continent is one government. It has no states, parties, parliament, generals or companies that can disagree with it | Simple | [Design](DESIGN.md#a-player-is-a-government) |
| A2 | Russia belongs to Europe, the Middle East belongs to Asia, and North and South America are one | Data | [Design](DESIGN.md#2-world-and-players) |
| A3 | Oceania does not act. It only gives CO2 | Simple | Design |
| A4 | Each region can change three things in a year. A poor government can do as much as a rich one | Choice | Design |
| A5 | All governments decide one time per year, at the same moment. Nobody can react to a crisis within the year | Simple | Design |
| A6 | A government that decides something can do it. No strike, court or official stops it | Simple | Rule 7 |
| A7 | What a government does is public. Only investments, aid and acts under “other” can be secret | Choice | Rule 3 |
| A8 | The numbers of every region are correct, and every government reads all of them | Simple | Rules, “What the players know” |

## B. The economy

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| B1 | Each region keeps its yearly rates of 1987 to 1997 until something changes them | Choice, from data | Rule 1 |
| B2 | The fall of the Soviet economy is not a part of the trend of Europe | Data | Rule 1 |
| B3 | The value of an economy in US dollars says how rich its people are. Prices do not differ between regions | Simple | Design |
| B4 | More people make a proportionally larger economy. Each person counts the same, also a child or an old person | Simple | Rule 1 |
| B5 | There is no bank crisis, crash, inflation or unemployment. The Asian crisis of 1997 goes no further than the history texts | Simple | “What chance decides” |
| B6 | Oil, gas and metals never run out and have no price. Energy is never short | Side effect | Rule 1 |
| B7 | Energy use follows the economy, and CO2 follows energy | Evidence | Rule 1 |
| B8 | New technology comes only through the trend and through policies. No invention surprises anybody | Simple | Rule 1 |
| B9 | Growth goes first to the richer half | Evidence | Rule 11 |
| B10 | Births follow the trend. Wealth, war and hunger do not change them | Simple | Rules 1 and 10 |
| B11 | A region never makes up for a bad year. The loss stays for ever | Side effect | Rule 1 |

## C. What a government can do

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| C1 | A policy always works. It starts one year after the payment, and corruption or bad luck takes nothing away | Simple | Rule 2 |
| C2 | The same policy costs each region the same share of its economy, and it changes the same rate by the same points | Choice | Rule 2 |
| C3 | An effect fades after five years if nobody pays for it any more | Choice | Rule 2 |
| C4 | A government can spend only a small part of its economy on new policies | Choice | Rule 2 |
| C5 | Schools, health care and pensions make incomes more equal. They give no growth, and they save no lives | Simple | Rule 3 |
| C6 | Roads, ports and cables bring growth, and they also raise energy use | Choice | Rule 3 |
| C7 | A government can help its people in a bad year, but only with debt. The help never takes away all the anger | Choice | Rule 11 |
| C8 | Help does more in a rich region, because food and homes cost the same everywhere | Choice | Rule 11 |

## D. Trade, aid and agreements

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| D1 | Trade makes both sides richer, by the same points. Nobody loses a job by it | Simple | Rule 3 |
| D2 | A trade cut hurts its target five times as much as its author | Choice | Rule 3 |
| D3 | The size of the author does not matter. Africa hurts America with a trade cut by as many points as America hurts Africa | **Side effect** | Rule 3 |
| D4 | Aid in money gives the receiver points of growth, and the size of the two economies does not matter. In a test, a small gift made Africa about US$1 billion per year poorer and America US$49 billion per year richer. The opposite gift cost America US$20 billion and gave Africa US$3 billion | **Side effect** | Rule 3 |
| D5 | Aid is always useful. It never feeds corruption or makes a region depend on others | Simple | Rule 3 |
| D6 | Every payer of a joint project gets the same large result, also if it paid little | Side effect | Rule 3 |
| D7 | A promise binds nobody. A broken promise goes in the record and has no other price | Choice | Rule 4 |
| D8 | Each region has one vote. The 3.6 billion people of Asia count as much as the 770 million of Africa | Choice | Rule 3 |
| D9 | A resolution compels nobody | Choice | Rule 3 |
| D10 | In 1997, only Africa has a debt to another player. It owes 60% to Europe and 40% to America | Choice. The sum is data | Rule 12 |
| D11 | What a debtor pays comes back to the lender as growth. A cancelled debt costs the lender only this | Simple | Rule 12 |
| D12 | A default costs credit for five years, and nobody uses force to get the money | Choice | Rule 12 |

## E. Climate and land

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| E1 | Warming follows the CO2 that the world has given off. Nobody knows how strong this link is | Evidence | Rule 5 |
| E2 | Only CO2 from fossil fuels and cement counts. A new forest takes up no CO2, and a cut forest gives none | Simple | Rule 3 |
| E3 | More warming brings more disasters, and larger ones | Evidence | Rule 5 |
| E4 | Disasters also happen with no warming | Choice | Rule 5 |
| E5 | Each region has the same chance of a disaster. It loses the same share of growth and food. The numbers of dead and displaced people are also the same, in a region of 730 million and in one of 3.6 billion | **Side effect** | Rule 5 |
| E6 | Nobody can prepare for a disaster. A dam, a warning or money changes nothing | Simple | Rule 5 |
| E7 | Warming has three points of no return. After each one, disasters come more often and land is lost everywhere | Choice, from games | Rule 5 |
| E8 | Between disasters, warming does no harm to harvests, health or work | Simple | Rule 5 |

## F. War

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| F1 | Force is money. Skill, courage, terrain and new weapons do not count | Simple | Rule 6 |
| F2 | Force gets weaker with distance, and bases reduce this loss | Evidence | Rule 6 |
| F3 | The stronger side wins more often than its strength alone says: the chance follows the square of its power | Choice, from a theory | Rule 6 |
| F4 | War starts only by an order. No war starts by accident, by a mistake or by one angry general | Choice | Rule 6 |
| F5 | An ally helps only if it gives an order. A treaty sends no soldiers | Choice | Rule 6 |
| F6 | A war between players happens in one region only. The attacker loses soldiers and money, and no homes or fields | Simple | Rule 6 |
| F7 | A victory is very profitable: tribute, resources, land or control of a policy | Choice. Historians disagree | [Design](DESIGN.md#war-can-pay) |
| F8 | It costs the winner nothing to hold what it took. It loses it when the people rise or when the loser gets stronger | **Side effect** | Rule 6 |
| F9 | Nobody wins a war in its first year | Choice, so that others can help | Rule 6 |
| F10 | A war does the same damage to the region where it happens, if the armies are small or large | Side effect | Rule 6 |
| F11 | Every war hurts the trade of the regions outside it | Choice | Rule 6 |
| F12 | People on taken land become people of the winner. They do not resist as a group of their own | Side effect | Rule 6 |

### Nuclear weapons

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| F13 | A region that has weapons can use them. No system fails, and nobody refuses the order | Simple | Rule 6 |
| F14 | A model can judge what a nuclear attack destroys | Choice | Rule 6 |
| F15 | An attack does not change the temperature of the world | Simple | Rule 6 |

## G. Food, homes and moves

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| G1 | Everybody in a region eats the same. There is hunger only if the mean of the whole region is too low | Simple | Rule 8 |
| G2 | Money does not buy food from another region. Food moves only by trade agreement or aid | Simple | Rule 8 |
| G3 | All farmland is equally good, and new farmland gives food at once | Simple | Rule 8 |
| G4 | Food does not keep until the next year | Choice | Rule 8 |
| G5 | The hunger of 1997 in Africa is normal. Only a lower food supply than in 1997 kills people or makes them angry | Side effect | Rules 10 and 11 |
| G6 | People leave only after war, hunger or disaster. Nobody moves for work, study or love | Simple | Rule 8 |
| G7 | People who lose their home in their own region never find a new one alone. They wait until somebody acts, and some of them die each year | **Side effect** | Rules 8 and 10 |
| G8 | Nobody dies of an epidemic. The deaths of a normal year stay in the trend | Simple | Rule 10 |
| G9 | A camp keeps people alive and gives them no work and no rights. It stays for as long as somebody pays | Evidence | Rule 8 |
| G10 | A home for a displaced person is a decision of the government. It takes many years for millions of people, and money cannot make it faster | Choice | Rule 8 |

## H. People and their government

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| H1 | One number holds what all people think: the share that is against the government | Simple | Rule 11 |
| H2 | The income of the poorer half counts. A loss of the richer half makes nobody angry | Choice | Rule 11 |
| H3 | People show what they feel, and every government knows it | Simple | Rule 11 |
| H4 | Inequality sets the anger of a normal year | Choice | Rule 11 |
| H5 | People compare their life with their own last year. They do not compare it with other regions or with a promise | Choice, from a game | Rule 11 |
| H6 | A loss hurts about twice as much as a gain helps | Evidence | Rule 11 |
| H7 | A good life is income, food, a home and a long life. Freedom, safety, faith, health and nature do not count | Simple | Rule 11 |
| H8 | People forget. A part of the anger goes away each year | Choice | Rule 11 |
| H9 | Newcomers always make people angry at first. After some years, they work and make the region richer | Evidence. Studies disagree about wages | Rule 11 |
| H10 | A new war brings people behind their government. A long or a lost war turns them away | Evidence | Rule 11 |
| H11 | The rules make no difference between a democracy and a dictatorship. There are no elections | Simple | Rule 11 |
| H12 | A government can fall only if more than half of the people are against it | Choice | Rule 11 |
| H13 | A fall is peaceful. It ends the policies, and nobody dies | Side effect | Rule 11 |
| H14 | The next government has the same character and the same memory, because it is the same model | Choice | [Design](DESIGN.md#a-player-is-a-government) |
| H15 | Anger makes a war inside a region more likely. The force of the government does not matter | Choice | Rule 6 |
| H16 | A war inside a region ends when fewer people are against the government, when both sides talk, or when they get tired. It does the same damage everywhere, and nobody wins | Choice. The length has evidence | Rule 6 |
| H17 | Police, censorship and propaganda do nothing by a rule. Crime has no number | Simple | Rules, “Weak points” |
| H18 | People also turn against the government when it gives homes to displaced people of their own region, but less than for newcomers | Choice | Rules 8 and 11 |
| H19 | People like to decide, and they always vote no if a third of them are against the government | Choice | Rule 13 |
| H20 | A government keeps its word about a vote. It can take the power back only in public | Simple | Rule 13 |

## I. Goals

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| I1 | A survey in a few countries says what a continent wants. For Africa, these are only Nigeria and South Africa | Data, but thin | [Design](DESIGN.md#goals) |
| I2 | A government wants five things, in a fixed order, until it falls | Choice | Design |
| I3 | People demand something only after they suffered. They never demand it out of hope | Choice | Design |
| I4 | A demand becomes a goal of the government. The government can still ignore it | Choice | Design |

## J. Chance and the referee

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| J1 | Chance decides six things only. It starts a war inside a region and never ends one. Most of history comes from decisions | Choice | “What chance decides” |
| J2 | A model can judge if an order is possible. In the last three runs it refused 1 of 818 orders | Choice | Rule 7 |
| J3 | A model can judge what a new idea does. In the last three runs it gave 287 effects, and none did harm to the region that got it. Since 26 December 2026, a stricter text and limits in code ask for a cost and a risk. No model has played with them yet | Choice | Rule 9 |
| J4 | One case makes a rule for all later cases, as in a court | Choice | Rule 9 |
| J5 | Large events are normal. We tell the referee to use two world wars and the depression as its scale | Choice | Rules, “The referee and the code” |
| J6 | Nobody gains for free. Each gain by a new idea has a price or a loser | Choice | Rule 9 |

## K. The players and their past

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| K1 | A language model can act as a government | Choice. It is the question of the artwork | Design |
| K2 | Fifteen decisions can stand for the past of a continent. We chose them | Choice | [Design](DESIGN.md#how-history-can-make-each-player-different) |
| K3 | A model can act as if it did not know what came after 1997. The last runs show that Sonnet does not fully do so | Choice | [Results](IMPLEMENTATION_PLAN/RESULTS_2.md) |
| K4 | The English Wikipedia is the memory of all four regions | Choice | Design |
| K5 | Governments forget the exact words of others after three years. They keep only their own diary and the common chronicles | Choice | Design |
| K6 | Governments speak English to each other, in short messages | Simple | Design |
| K7 | One model can write the common history fairly for all | Choice | Design |

**Where our ideas come from.** Most of our sources are Western: the World Bank, the UN Charter, American opinion polls and English texts. Some rules come from strategy games, such as Civilization and Victoria 3. These games also hold beliefs about growth, war and power.

## Proposed, and not in the program

**Control.** The more a government spends on police and censorship, the less likely it is that people rise. If they rise, it is larger and worse. This rule would change H13, H15, H16 and H17. Studies disagree about what repression does, so it is a choice.

Megan decided on 26 December 2026:

1. Police work and control are one thing in the rules, for now.
2. People still forget old wrongs under control. Strong control makes them angry too.

**Four side effects.** We look for better rules for gifts (D4), trade cuts (D3), lost homes (G7) and the cost to hold a region (F8).
