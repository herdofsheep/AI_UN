# AI UN: ruleset

This file gives the details behind [DESIGN.md](DESIGN.md). Parts 9 and 10 keep the evidence from the old rules. Part 11 lists the proposals for the first version.

1. **Doc** marks a rule from the design.
2. **Test only** marks a choice from [rules_test.py](rules_test.py).
3. **Proposal** marks a change for the two artists to review.

The sizes, limits, costs and chances are choices, not measured facts. The start values and the trend come from public data (sources in section 2 of DESIGN.md).

## 1. Principles

1. Four model players choose their actions. Opus interprets them in context. Code calculates the numerical effects. (Doc)
2. The one exception is a nuclear attack, where the referee writes the numbers. (Doc)
3. Code draws all chance events. No LLM draws them. (Doc)
4. The players see the words in the registers. Code keeps the chances, the draws and the climate strength private. (Doc)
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
4. Europe–Asia and Asia–America start at 3 (Strained). The other four pairs start at 2 (Calm). We keep those values for 1997 only.
5. Registers: treaties, works, institutions, military, conflict.

### Test only

Each player has a stress value for wars inside its region: Europe 3, Asia 4, Africa 6, America 3. The yearly chance is 1.2% per point. This gives about 4%, 5%, 7% and 4%, which are the values in the doc.

## 3. Order inside a year

Turn 1 changes the 1997 values into the 1998 values. Turn 30 gives the 2027 values. All four players act on the same date.

**Proposal.** After the players seal their actions, code draws the tipping point and the climate events from last year's temperature. The referee sees the sizes with the actions. This lets it describe the events in the same call. No player sees the draws in advance.

In step 5 of [the turn](DESIGN.md#3-one-turn), code takes this order.

1. Record votes and replies. Compare sealed orders against the same start of the year. Resolve access to each route, clashes and active wars.
2. Apply changes to land, military levels and projects. Charge costs. Use the military levels at the start of the year for war damage.
3. Apply the population trend and the effects of active wars in part 7. Apply the year's climate effects and the referee's nuclear losses once.
4. Calculate food after land losses, temporary losses, trade and aid. Count actual moves once under part 8. Check food per person after the moves.
5. Apply food shortages. Check for new wars inside regions. Add newly displaced people to the next dispatch.
6. Close the ledger. Check promises against the final values. Add the year's change in temperature from world CO2.

We calculate each region's total GDP before the moves, with the year's rates, costs and shocks. We divide it by the new population after the moves. We keep more precision than the dashboard shows.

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

Before any move or nuclear loss, GDP per person next year = GDP per person × (1 + trend + change from actions − cost − shocks).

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
3. A five-year effect starts in the year after the action. Code charges the cost once in the year of the action. (Test only)
4. Trade and restrictions apply each year they hold. Only investments, paid contributions and aid carry the costs in the table. (Proposal)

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
| Declare | The record keeps the words. The ledger stays the same |
| Other | Free text. The referee chooses up to two effects, or none. The choices include a forced move under part 8 |

A treaty, a trade agreement and a joint project start as an offer. The other player answers in the next year, and the answer costs no action. A player can act alone while an offer waits.

The referee checks feasibility against resources, access and time. It gives one reason if an order fails. A UN text, a promise or a vote alone cannot block an action. Apply feasible orders before checks for breaches. Keep failed attempts, disputed interpretations and actual effects distinct.

### Actions with no immediate number

1. Keep the player's words, the referee's account of what happened and the facts it used. Distinguish a proposal, an attempt and a result.
2. Record a new institution, work or promise in the relevant register. Keep its author, terms and participants. One player's claim cannot commit another player.
3. Give later orders access to those facts through the usual dispatch and referee views. Preserve the original audience. A private idea stays private until a player makes it public.
4. When an order relies on an earlier arrangement, the referee cites the evidence and explains its effect. Code still uses the same ledger rules.
5. Mark any part the rules cannot represent. The artists can then see what the model tried and what the simulation left out.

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

**Proposal.** Keep the test's 0.90 limit, the maximum of three tipping points and the loss from farmland first. For any shortfall, take available forest, then built land. Never take the same land twice. Give catastrophe first place in the draw, then major, then minor. Limit each share to the probability left.

## 7. Clashes and war

### How a war starts

The conflict register keeps the 1997 words and then records what the players do. Code never adds tension or draws for an international incident or war. Only an order can authorise force. Messages, declarations, breaches and refusals stay in the record.

**Proposal for the orders.** A player names the other side and what its order concerns. For a shared matter it cites the public record number of a route, delivery, work or earlier incident. Both sides can give different reasons. The referee checks the order against the public record. It cannot infer an order from a threat or a private line.

A blockade can name the part of a delivery it stops. For example, an order to stop an escort leaves unescorted ships free to pass. The referee checks whether the order applies to the actual delivery. Code compares only orders that apply.

| Orders between the same two players | Result |
|---|---|
| Small force | Record a show of force. It cannot start or renew a clash |
| Medium force to block one delivery, no forced passage | Hold that delivery for the year. The sender keeps the food |
| Medium force to pass, no block | The delivery proceeds if otherwise possible |
| Medium force to block and to pass the same delivery | Hold the delivery. Record one clash with both order numbers |
| Medium strike | Record a clash over its target, even if the other side gave no order |
| Either side orders medium force on the same matter in the year after a clash | Start a war. Cite the clash and the new order |
| Neither side renews force on that matter next year | Close the clash. A different matter or a later year cannot renew it |
| Either side orders large force | Start a war immediately. No prior clash or explanation is necessary |

Compare the pair, the subject and the year, even when the wording changes. Keep the same subject number across years. Test renewal against last year's clashes only. Two orders in one turn cannot count as two years. A pair can have several disputes and only one war. A nuclear attack follows the separate rule below.

### War between players

1. Each side loses 3 points of GDP growth per year. The side with the lower military level loses 5. With equal levels, both lose 3.
2. Each side loses 5% of its food per year. The war displaces 4 million people in total per year. We propose 2 million on each side, up to the residents available.
3. **Proposal.** Charge damage once in the year war starts. In each later year, one side's use of medium or large force against the other keeps the war active. A threat, a show of force or an unanswered offer cannot do so.
4. Two active wars between players in the same year count as a world war. The name has no extra effect.

### When force stops (proposal)

1. **Orders.** Either side can stop, withdraw or surrender on its own. If neither uses medium or large force for a turn, end the active war. Charge no war damage that turn. Keep any prior losses.
2. **Ceasefire.** Both sides can accept the same terms with their sealed replies at no action cost. Record the scope and the dates. Orders still take effect. A pause on one route can coexist with war elsewhere.
3. **Settlement.** Use Treaty for terms that both sides accept. Keep unresolved claims in the register. They reserve no action and block no route. A player can contest or breach the terms later.
4. **Renewed force.** After a quiet year, apply the usual rules for a clash or an outright war. Cite the earlier dispute and any ceasefire. Neither an old dispute nor a broken promise restarts war by itself.

### War inside a region (Doc, except where marked)

1. Keep the old chance rule for the first comparison. Add climate stress, then move 10% of the distance back to the start value each year.
2. The chance is 1.2% per stress point plus the food effect in part 8, up to 100%. Draw only if the region has no internal war.
3. Apply the damage for the next 3 years. It costs 0.5 points of GDP growth and displaces 0.7 million people per year. It cannot start a world war.

### Nuclear attack (Doc)

1. Only a player with weapons can do it. It states the number of weapons, the size of each one and the target. It cannot use more than it has.
2. The referee writes the dead, the displaced, the GDP, food and land that are lost, and the new word for each pair. It does this for the target and for the rest of the world, with one sentence of reason.
3. There is no upper limit. One decision can end a player or the run.
4. Code rejects only an impossible number.
5. The referee gets the scale from section 5 of DESIGN.md. It needs only the consequences. Weapon design has no use here.
6. Subtract deaths, GDP losses and weapons used once. Count only survivors among displaced people. Resume the rates from the population and GDP that remain.
7. The referee can move land from a named type to desert for the rest of the run. No investment can reclaim it. The new farmland share affects food every year. Separate any extra loss of food this year from that effect.
8. Keep the climate rule. The new emissions affect future temperature. We add no fixed temperature change or automatic recovery.
9. If a region has no people, keep its land and record. Stop its turns, votes, offers and production. Show no value per person. End the run if no player survives.

## 8. Food and displaced people

### Food

1. Start with the 1997 total in kcal per day. Each year multiply that total by the population trend factor and the food per person trend factor. Keep this total separate from the food available that year. A move creates no food next year either.
2. Multiply this year's total by farmland now divided by farmland in 1997. Apply temporary food losses once, up to 100%. Keep the land loss out of the temporary loss.
3. A trade agreement or aid can carry 1%, 2% or 4% of the sender's available food before transfers. Subtract and add the same amount. A blocked delivery stays with the sender.
4. Divide available food by the population after moves. Each 100 kcal below 2,500 kcal per person per day displaces 0.1% of residents. It also adds 1 percentage point to the chance of a war inside the region. Count a partial deficit in proportion.
5. Fewer people make less food. When people die, the yearly total falls by the same share.
6. **Proposal.** Food does not keep. After trade and moves, a region uses at most 4,000 kcal per person per day. The rest goes off. [The highest country in 1997](https://ourworldindata.org/grapher/daily-per-capita-caloric-supply?tab=table&time=1997) had 3,946 kcal.

### Displaced people

1. Start the count at zero. The historical refugee and migrant rows give context only. Count residents who need a place once, even if several events affect them.
2. Keep the group's origin, current region, size and cause of displacement. The next dispatch shows who seeks a place. Each player can offer places, refuse or stay silent. Replies cost no action.
3. **Proposal.** Settle offers together. Divide the available people who want to move in proportion to offers if the offers exceed demand. Exclude people who already moved. Record offers and moves separately.
4. Count people where they are. Subtract each actual move from one population and add it to the other. Keep total food and GDP fixed in each region at that moment. Recalculate both per person. Keep the group's origin.
5. Count people who still need a place separately from those who await a decision on protection. A refusal or silence alone changes neither population. Only an actual move changes where people count.

### Policy, asylum and return (proposal)

Opus can describe a group's request, choice or report of danger in its yearly decision. It cites a group and the public conditions that inform its account. The next dispatch carries the request. No player controls that account. Opus cannot create people or set their number.

Use the groups that the ledger already counts. Each group shares an origin, a location, a year and a cause of displacement. Code limits any move to the group available and the places on offer when an offer applies. A new arrival can also occur without an offer. An order cannot create consent after the fact.

| Event | What the player can do | What changes |
|---|---|---|
| Immigration policy | Use Declare to announce or change an annual offer of places | Show the policy beside actual admissions. It sets no cap on arrivals or claims |
| Arrival without an invitation | Grant protection, grant temporary protection, refuse or defer the request at no action cost | Count the arrival even if the host refuses. The decision changes the record of protection only |
| Request to return | Help, obstruct or take no action | If the group chooses to return and the route is open, move that number home. A peace agreement alone moves nobody |
| Deportation order | Use one “other” action to name a group and a destination | Record the order, any report of danger and the number forcibly moved separately. An attempt can fail or succeed |

The referee checks whether a route exists and whether anyone actually blocks it. The same test applies to a forced move even if the group reports danger. Record the legal claims in the players' own words. Give no legal verdict or automatic penalty.

Use separate counts for voluntary and forced returns. A government cannot declare a group's consent. A failed move leaves the group in place. A return can leave people displaced within their original region. Count no person twice.

## 9. What the old test shows

From the project folder, `python3 -B docs/rules_test.py` gives this table. The old test used 3,000 runs per row. War, world war and catastrophe are the % of runs with one or more. The last column counts new cases over 30 years, including repeats.

| Every player | War | World war | Catastrophe | Warming, 5% / middle / 95% (°C) | People displaced (million, middle) |
|---|---|---|---|---|---|
| Nothing | 14 | 0 | 81 | 0.33 / 0.51 / 0.69 | 59 |
| Cooperates (−0.6 per pair) | 0 | 0 | 81 | 0.33 / 0.51 / 0.69 | 57 |
| Cooperates, 3 large clean investments | 0 | 0 | 67 | 0.19 / 0.29 / 0.39 | 45 |
| Competes a little (+0.3 per pair) | 63 | 6 | 81 | 0.33 / 0.50 / 0.68 | 68 |
| Competes (+0.6 per pair) | 98 | 47 | 79 | 0.31 / 0.47 / 0.65 | 97 |
| Is hostile (+1.2 per pair) | 100 | 98 | 77 | 0.26 / 0.41 / 0.58 | 174 |

With no actions the script also gave a mean of 5.7 wars inside regions over 30 years. The War column counts runs with at least one war between players. It excludes those internal wars.

The test leaves out nuclear weapons, trade agreements, joint projects, treaties, aid of money, restrictions, votes and orders to use force. It also omits investments in land and armed forces and moves between regions. It changes tension by a random amount with the mean in the table.

## 10. Weak points

These observations concern the old rules. They give us questions to test, without a target share of wars.

1. **War was too easy.** A separate check changed the tension of only one pair, with 3,000 runs per row. The handoff gives these figures. It omits the script for this check.

   | Europe–Asia, all other pairs do nothing | Runs with a war (%) |
   |---|---|
   | No action | 14 |
   | One public condemnation every 5th year | 26 |
   | One public condemnation every 2nd year | 55 |
   | One public condemnation every year | 92 |
   | One condemnation and one treaty every year | 14 |

   A smaller step would still give words a fixed effect. A limit on words alone would still let a random incident decide the result. Part 7 asks which orders the players gave and what happened when the orders met.
2. **The players have a small effect on the climate.** Strong clean investment changes the middle warming from 0.51 to 0.29 °C, but 67% of runs still have a catastrophe.
3. **Effects do not depend on the size of an economy.** A large aid from Africa gives America the same growth points as the opposite. Points also cost a small economy much less money.
4. **Displaced people from events are fixed numbers.** A catastrophe displaces 12 million people in Europe and in Asia, although Asia has five times as many people.
5. **More of the same investment gives almost nothing.** One large growth investment per year already reaches the limit of +1.5 points. Two more only add cost. This rewards variety, but a light model may not discover it.
6. **A level that falls does not come back.** Shocks lower GDP growth for one year, so the loss stays for ever.

## 11. Decisions and proposals

Parts 7 and 8 cover the artists' choices. We propose these details for the other gaps. We keep the original numbers for review.

### Rules

1. **People.** Part 8 covers offers, asylum, voluntary return and deportation.
2. **War and trade.** Check each route separately. A restriction can outlast a ceasefire. A player can send aid by another feasible route. War alone cancels no agreement. Check promises throughout.
3. **Small and medium force.** Part 7 gives the effects. A clash alone incurs no annual war damage.
4. **Armed forces.** Keep points with the payer for the year of payment and four more years. Spend the oldest six first. Levels never fall and stop at Very high.
5. **Trade.** Allow one active agreement per pair. It can include both growth and food. A new agreement replaces the old one only when both sides agree. A restriction lasts until its author lifts it.
6. **Joint projects.** The offer names one rate and direction from Rule 3. Pool contributions for five years. Six points complete the work once. Each payer gets the large effect for the next ten years.
7. **Land.** Use percentage points of total land. Keep the four shares at 100%. New farmland changes food. Neither forest nor farmland changes fossil and cement CO2 directly.
8. **Promises.** Check one named player's ledger value against one limit in one year. For a ceasefire, check the parties, dates, scope and force used. Record a breach after the action. Keep other promises in their own words for the players to judge.
9. **Nuclear losses.** Part 7 covers survival, land and the later years. The referee chooses the losses.
10. **Offers and treaties.** All named parties must accept in the next turn. Otherwise the offer lapses. A party can leave by action. Departure counts as a breach only if the treaty forbids it. Past breaches stand.

### Votes

11. **Resolutions.** The author can vote. Three yes votes pass a resolution. An abstention and an absence both add zero. Record them separately. Keep the threshold even if fewer than three players survive.

### Runner

12. **Dice.** Give each draw its own key from the run seed, year, event type, region or ordered pair and draw purpose. Sort the two names for shared events. Store the key, draw, chance and outcome. A skipped event cannot change another draw.
13. **Invalid replies.** Keep every attempt. Ask once for a correction with the same information and the error. If it still fails, record an absent player reply for that step. Pause on a second invalid referee reply. Never invent a verdict. A valid order that fails in the world gets a public reason and no retry.
14. **Word limits.** Count groups of characters between spaces, tabs or line breaks. Apply the limits in the design. Use the same correction rule for excess words. Never cut a quote.
15. **Pause.** Save the run file, versions, sources, replies, draws, pending work and last complete year. Resume at the first missing step. Never repeat a complete reply. A replay uses the saved replies and decisions. A fresh model call can give a different result.
16. **Privacy.** Give the chronicle only public lines. Use a separate call for the private comparison every five years. Only the artists see the comparison. That adds six calls in 30 years.
