# AI UN · The four governments

[The default experiment](../experiments/first.toml) starts at the end of 1997. Each government gives its first orders in 1998.
[The six-year test](../experiments/test.toml) uses the same players. [The earlier experiment](../experiments/continents.toml) keeps the continents.

## Who acts

| Government | Territory | 1997 population, millions | GDP, trillion 2015 US dollars | CO₂, Gt | Warheads |
| --- | --- | ---: | ---: | ---: | ---: |
| USA | United States alone | 273.5 | 12.038 | 5.676 | 10,903 |
| China | Mainland China and Hong Kong | 1,247.6 | 2.410 | 3.557 | 232 |
| Europe | Our World in Data Europe except Russia, including the UK and Ukraine | 582.5 | 13.277 | 4.785 | 653 |
| Russia | Russian Federation within its 1997 borders | 147.9 | 0.704 | 1.486 | 15,442 |
| Rest of World | All other territories, plus emissions from international transport | 3,673.4 | — | 8.928 | — |

Europe speaks for one region. Only some of its states belong to NATO or the EU. Britain and France supply its nuclear stock.
China includes Hong Kong throughout the comparison period to avoid a jump in 1997. Taiwan and Macao fall outside this player.

Rest of World has no agent, messages, votes, orders, debts or separate economy. Its population gives context only.
It accounts for about 62% of the world population. Trade and restrictions use the GDP of the four players alone.
Rest of World contributes the difference between world CO₂ and the four players' CO₂. Its emissions grow by 3.53819% per year.
The starting totals are 5,924.79 million people and 24.432 Gt CO₂.

## The diary and the goals

[The new history](../history_four/) holds 23 entries per government, 20 public positions and 38 cases for the small library.
The diaries describe decisions from the perspective of governments of the time. They are reconstructions. The source titles match the pages in [the local library list](../library/pages.toml).
Each diary gives an event one entry. Other governments can remember the same event from their own side.
A public position records what still applies in 1997. For example, the USA remembers the Korean War and the register records the armistice.
The USA diary also records troop deployments in World War II, Cold War containment and the First Gulf War.

[The list](../history_four/goals.toml) gives each government eight historical options and five survey options.
The historical options cite a diary topic and year. The survey options use the original World Values Survey figures and IHSN links.
The survey wave spans 1995–98. The European examples come from Sweden, West Germany and Spain. They cannot represent all of Europe.
The China survey covers the mainland. The model sees each goal and its source category. It sees no survey percentages or event weights.

Each new government chooses **four historical goals and one survey goal**. It ranks all five freely.
The 80/20 split controls which goals enter the list. It gives no guarantee about the share of orders that follow them.
The program checks the split after each reply and also applies it to the fallback after three failed attempts.
A government that replaces another chooses again. Later demands from the people and the rich still take precedence.
The dashboard shows the source, evidence and reason for each choice under **Goals, words and acts**.

## An experiment with more weight for the diary

The default leaves `diary_first` off. To compare the same sample with the diary first, use these rows in a file beside `first.toml`.

```toml
base = "sample/four.toml"
name = "sample-diary-first"

[goals]
diary_first = true
```

With this option the [order prompt](../prompts/diary_first.md) asks for a relevant precedent and its year in the private line.
If the lesson conflicts with a chosen goal, the prompt gives the lesson priority. No event gets a score.
This changes an instruction. Only a comparison with model replies can show whether decisions change.
For that comparison, keep the seed, models and rules the same. Compare the cited precedents and orders in each year.
The sample tests the text and rules with scripted replies.

## Trends and missing data

[The start values](../data/four.toml) keep the compound annual rates from the sources. Each rate uses the two endpoints shown here.

| Player | Years | GDP per person per year | Food per person, years |
| --- | --- | ---: | --- |
| USA | 1987–97 | +1.997% | 1987–97 |
| China | 1987–97 | +8.175% | 1987–97 |
| Europe | 1990–97 | +1.549% | 1992–97 |
| Russia | 1989–97 | −6.388% | 1992–97 |

1. **Russia.** The World Bank series lacks 1987 and 1988. The first Russian figure is 1.197 trillion dollars in 1989. The 1997 figure is 0.704 trillion. The trend includes the collapse of the Soviet economy. We use Russia's own series throughout.
2. **Europe.** A 1990 start includes more eastern European economies. The GDP trend uses the same countries for GDP and population at both dates. They cover 99.77% of recorded 1997 GDP and 98.13% of the region's population. Serbia, Montenegro and San Marino contribute to 1997 GDP only. The 1997 total lacks separate rows for Kosovo, Liechtenstein, the Vatican, Åland, the Faroe Islands, Guernsey, Gibraltar and Jersey. Some territories can sit inside another country's series.
3. **Energy and food.** We subtract Russia from the European totals. We use population to combine or subtract food supplies. Energy intensity compares regional energy with matched GDP, so their borders can differ slightly. The Russian food series starts in 1992.
4. **Income.** The World Inequality Database gives the income shares of the richest 1% and poorer half before tax. Its European aggregate and mainland China serve as proxies. Their borders can differ from the players' borders.
5. **Land.** The European land estimate adds 33,000 km² for Belgium and Luxembourg and 102,000 km² for former FR Yugoslavia. Several small territories lack separate rows. China lacks a Hong Kong forest row. The source gives zero for Hong Kong farmland.
6. **Force.** Military expenditure uses current US dollars. GDP uses constant 2015 dollars. Their ratio can mislead. The European sum lacks separate figures for Bosnia and Herzegovina, Montenegro, Kosovo and several small states and territories. China uses the mainland military budget.
7. **People.** Refugees by origin in 1997 and migrants in 1995 give context only. The source combines Serbia and Kosovo for refugees. Other missing rows can mean no report. The ledger starts with no active groups of displaced people.
8. **Choices.** The simulation starts with no bilateral debt balances because the old balances belonged to the continents. This omits real debts. We set the six political relationships and military reach by judgement. Initial opposition among the rich is 30%. For the people it is 60 minus twice the poorer half's income share.

## What happens after 1997

The Russian trend raises the richest 1%'s income share by 13.35% of itself each year. At that rate it exceeds 100% within 16 years.
The Chinese and Russian GDP trends also reflect exceptional periods. We use a ten-year transition as an assumption for all four players.

1. The ledger uses the historical rates in 1998.
2. Each year it moves one tenth of the original distance towards the targets in `world.transition`.
3. From 2008 GDP per person grows by 1.38248% and energy per unit of GDP falls by 1.3577% before orders and shocks. These are the world rates for 1987–97.
4. Both income shares then stay constant before transfers. Population, food and carbon intensity keep their original rates.

The dashboard uses the same transition for its comparison without orders. The continent experiments keep their original rates.

## Check the numbers

[The script](../data/derive.py) names every source series. It reads World Bank GDP, land and military expenditure, plus Our World in Data tables.
It caches the source files locally. Use an empty cache folder to check for later revisions.
It lists missing rows, prints the calculated values and stops on a difference from the run file. It never changes that file.

```bash
uv run python data/derive.py .context/tmp/data
```

The sample needs no downloads or model calls once the project dependencies are in place.

```bash
uv run aiun run experiments/sample/four.toml
```
