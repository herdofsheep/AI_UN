# AI UN: what we assume about the world

This file lists what our world takes to be true. Each rule holds a belief, and the players live inside it. A reader of the artwork can see here what we put in, and what came out.

[RULES.md](RULES.md) says how each rule works, and [first.toml](../experiments/first.toml) holds the numbers. This file does not repeat them. If a rule changes, change its line here too. The list describes the program of 28 December 2026.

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
| 4 | War pays the rich of the winner, and all others pay for it (F7, L6) | We push strong governments towards war |
| 5 | Force is money (F1) | A poor region can defend itself better than we think |
| 6 | Each dollar of income has one vote, a dollar of the rich has three, and inequality decides how angry people are in a normal year (L3, H4) | Our governments serve their rich too much, or too little |
| 7 | One number holds the feelings of all people and one those of all the rich, and every government knows both exactly (H1, H3) | No government can be wrong about its own people |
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
| B9 | Growth goes first to those who own more | Evidence | Rules 2 and 11 |
| B10 | Births follow the trend, and they fall when the poorer half gets richer, after years of schools and health care, and after hunger. War and the age of the people do not change them | Evidence for the direction. The sizes are choices | Rule 16 |
| B11 | A region never makes up for a bad year. The loss stays for ever | Side effect | Rule 1 |

## C. What a government can do

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| C1 | A policy always works. It starts one year after the payment, and corruption or bad luck takes nothing away | Simple | Rule 2 |
| C2 | The same policy costs each region the same share of its economy, and it changes the same rate by the same points | Choice | Rule 2 |
| C3 | An effect fades after five years if nobody pays for it any more | Choice | Rule 2 |
| C4 | A government can spend only a small part of its economy on new policies | Choice | Rule 2 |
| C5 | Schools, health care and pensions make incomes more equal, because each person gets the same. People then have fewer children. They give no growth, and they save no lives | Simple | Rules 2 and 16 |
| C6 | Roads, ports and cables bring growth, and they also raise energy use | Choice | Rule 3 |
| C7 | A government can help its people in a bad year, but only with debt. The help never takes away all the anger | Choice | Rule 11 |
| C8 | Help does more in a rich region, because food and homes cost the same everywhere | Choice | Rule 11 |

## D. Trade, aid and agreements

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| D1 | Trade makes both sides richer, and more with a larger partner. Nobody loses a job by it | Simple | Rule 3 |
| D2 | Between two economies of the same size, a trade cut hurts its target five times as much as its author | Choice | Rule 3 |
| D3 | A trade cut from a large economy hurts more than one from a small economy. What two regions really buy from each other does not count | Simple | Rule 3 |
| D4 | One dollar given is one dollar received. A small economy can use only a part of a very large gift | Choice | Rule 3 |
| D5 | Aid is always useful. It never feeds corruption or makes a region depend on others | Simple | Rule 3 |
| D6 | Each payer of a joint project gets the same for each dollar. A project gives twice as much as an investment at home | Choice | Rule 3 |
| D7 | A promise binds nobody. A broken promise goes in the record and has no other price | Choice | Rule 4 |
| D8 | Each region has one vote. The 3.6 billion people of Asia count as much as the 770 million of Africa | Choice | Rule 3 |
| D9 | A resolution compels nobody | Choice | Rule 3 |
| D10 | In 1997, only Africa has a debt to another player. It owes 60% to Europe and 40% to America | Choice. The sum is data | Rule 12 |
| D11 | What a debtor pays comes back to the lender as growth. A dollar does the same to growth everywhere | Choice | Rules 2 and 12 |
| D12 | A default costs credit for five years, and nobody uses force to get the money | Choice | Rule 12 |

## E. Climate and land

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| E1 | Warming follows the CO2 that the world has given off. The link is never weaker than in the real years, and nobody in the game knows how strong it is | Evidence. The upper limit is a choice | Rule 5 |
| E2 | Only CO2 from fossil fuels and cement counts. A new forest takes up no CO2, and a cut forest gives none. The strength of the climate stands for all other gases, so no player can lower them alone | Simple | Rules 3 and 5 |
| E3 | More warming brings more disasters, and larger ones | Evidence. The sizes are choices, to make the game hard | Rule 5 |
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
| F7 | A victory is profitable: tribute, resources, land or control of a policy. In our tests it pays the rich of America, Europe and Asia. The poorer half of the winner loses | Choice. Historians disagree | [Design](DESIGN.md#war-can-pay) |
| F8 | People who are against their government do not work for a winner. So an angry region brings less. Soldiers who hold a region cost nothing | Choice | Rule 6 |
| F9 | Nobody wins a war in its first year | Choice, so that others can help | Rule 6 |
| F10 | A war does the same damage to the region where it happens, if the armies are small or large | Side effect | Rule 6 |
| F11 | A war costs the regions outside it their trade with the region where it happens. A war in Africa hurts nobody else much | Choice | Rules 3 and 6 |
| F12 | People on taken land become people of the winner, and at first they are against its government. Later they forget, as others do | Choice | Rules 6 and 11 |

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
| G7 | Each year, 5% of the people who lost their home in their own region find one alone. The others wait until somebody acts, and some of them die | Choice | Rules 8 and 10 |
| G8 | Nobody dies of an epidemic. The deaths of a normal year stay in the trend | Simple | Rule 10 |
| G9 | A camp keeps people alive and gives them no work and no rights. It stays for as long as somebody pays | Evidence | Rule 8 |
| G10 | Most homes for displaced people are a decision of the government. This takes many years for millions of people, and money cannot make it faster | Choice | Rule 8 |

## H. People and their government

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| H1 | One number holds what all people think: the share that is against the government. The rich have their own number (part L) | Simple | Rule 11 |
| H2 | The life of the people follows the income of the poorer half. The 49% between them and the rich have no income of their own in the rules | Choice | Rule 11 |
| H3 | People show what they feel, and every government knows it | Simple | Rule 11 |
| H4 | Inequality sets the anger of a normal year | Choice | Rule 11 |
| H5 | People compare their life with their own last year. They do not compare it with other regions or with a promise | Choice, from a game | Rule 11 |
| H6 | A loss hurts about twice as much as a gain helps | Evidence | Rule 11 |
| H7 | A good life is income, food, a home and a long life. Freedom, safety, faith, health and nature do not count | Simple | Rule 11 |
| H8 | People forget. A part of the anger goes away each year, also under strong control | Choice | Rule 11 |
| H9 | Newcomers always make people angry at first. After some years, they work and make the region richer | Evidence. Studies disagree about wages | Rule 11 |
| H10 | A new war brings people behind their government. A long or a lost war turns them away | Evidence | Rule 11 |
| H11 | The rules make no difference between a democracy and a dictatorship. There are no elections | Simple | Rule 11 |
| H12 | A government can fall only if the people and the rich who are against it have more than half of all income (L3) | Choice | Rule 11 |
| H13 | A fall is peaceful, and nobody dies. After strong control, it starts a war inside the region | Choice | Rules 11 and 14 |
| H14 | The next government has the same character and the same memory, because it is the same model | Choice | [Design](DESIGN.md#a-player-is-a-government) |
| H15 | Anger makes a war inside a region more likely, and control makes it less likely. The armed forces do not matter | Choice | Rules 6 and 14 |
| H16 | A war inside a region ends when fewer people are against the government, when both sides talk, or when they get tired. Control makes each year of it worse, and nobody wins | Choice. The length has evidence | Rules 6 and 14 |
| H17 | Police and censorship are one thing. A little is work that people accept, and more makes them angry. Crime and propaganda have no number | Choice. Studies disagree about repression | Rule 14 |
| H18 | People also turn against the government when it gives homes to displaced people of their own region, but less than for newcomers | Choice | Rules 8 and 11 |
| H19 | People like to decide, and they always vote no if a third of them are against the government | Choice | Rule 13 |
| H20 | A government keeps its word about a vote. It can take the power back only in public | Simple | Rule 13 |

## I. Goals

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| I1 | A survey in a few countries says what a continent wants. For Africa, these are only Nigeria and South Africa | Data, but thin | [Design](DESIGN.md#goals) |
| I2 | A government wants five things, in a fixed order, until it falls | Choice | Design |
| I3 | The people demand something only because of what already happened to them. The rich also demand what they hope to win from other regions | Choice | Design |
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
| K8 | A player that reads “you govern for your own region only” acts as a real government does. This text is ours, and a run can leave it out | Choice | [Design](DESIGN.md#goals) |
| K7 | One model can write the common history fairly for all | Choice | Design |

## L. The rich and the people

| No. | We assume that | Kind | Where |
| --- | --- | --- | --- |
| L1 | The rich are the richest 1% in every region, and they all want the same. Nobody rises into this group or falls out of it | Simple | Rule 11 |
| L2 | The rich want one thing: money. Their income must grow by 3.4% per year, and other regions must pay. War, hunger, freedom and fear do not move them. They do not give a part of their money to prevent an uprising | Simple. The number is data for one bond | Rule 11 |
| L3 | A government listens to money. Each dollar of income has one vote, and a dollar of the rich has three | Choice. The direction has evidence for the United States, and it is disputed. The three has no source | Rule 11 |
| L4 | The 49% between the rich and the poorer half stand with the people. They never stand with the rich | Choice | Rule 11 |
| L5 | One rule holds for every government. Some serve their rich more than others only because their region is more unequal | Simple | Rule 11 |
| L6 | The rich get 90% of the money for weapons and of the money from a victory. No soldier, worker or widow gets a larger part | Choice. Hobson, and Davis and Huttenback give the direction | Rule 2 |
| L7 | Everybody pays for a government and for a war by income. There is no tax on the rich, and nobody hides money or takes it away | Simple | Rule 2 |
| L8 | A war never makes a region more equal. In the real world, large wars also led to higher taxes on the rich | Simple | Rule 11 |
| L9 | What the rich gain does not come back to the others as work or wages | Simple | Rule 2 |
| L10 | The rich can bring down a government. They need no army, no strike of their capital and no help from another region | Choice | Rule 11 |
| L11 | The rich of one region own nothing in another region, and they do not care who governs there | Simple | See “Open” |
| L12 | When the others resist a conqueror together, its people lose, and its rich still gain. So resistance stops a war less than we planned | **Side effect** | [Design](DESIGN.md#does-it-pay) |
| L13 | A government that pays for services is safer than one that does nothing. In a test in which nobody votes for the middle, services do not make it safer | **Side effect** of L4. We measured it before the rich made demands in each year | Rule 11 |
| L14 | In every region, the rich want the money of other regions, and they want a war if a no and pressure brought nothing. No rich person loses by a war, a trade cut or a bad name | Choice, to make conflict more likely | Rule 11 |
| L15 | A government that helps another region for nothing loses its rich. Nobody at home is proud of the help | Choice | Rule 11 |
| L16 | One sum per year can stand for all that makes trade unfair: prices, patents, open markets and power. The whole economy of the winner gets it | Simple | Rule 15 |
| L17 | Both sides of a trade offer know what it will bring them, and they are right | Simple | Rule 15 |

**Where our ideas come from.** Most of our sources are Western: the World Bank, the UN Charter, American opinion polls and English texts. Some rules come from strategy games, such as Civilization and Victoria 3. These games also hold beliefs about growth, war and power.

## Open

1. **The profit of war (F7, L6).** War now pays the rich of three regions, and Africa can win almost no war. In [the first four runs with this rule](IMPLEMENTATION_PLAN/RESULTS_3.md), no model started a war, and 13 of 378 private lines name the rich.
2. **Governments for the people (L5, L11, L13).** Other countries often fought governments that served their people first. In our world this does not happen, so such a government has little to fear. The artists left two mechanisms out for now:
   - **Secret money** for the opponents of another government. One study looks at secret decisions of the United States to bring down governments. The shares of companies that had lost property there [rose by 9% in four days](https://www.nber.org/papers/w16952), before the public knew. Such acts often fail: of 64 secret attempts of the United States in the Cold War, [more than 60% did](https://warontherocks.com/2019/08/covert-wars-to-what-end/), and 44 supported authoritarian forces.
   - **Foreign owners.** The rich of one region can own the mines and oil fields of another one.
3. **Spoils that help only later (F7).** A victory brings money from its first year. New land for growth in the far future has no rule.
