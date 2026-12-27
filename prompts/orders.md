# Sealed orders for {{year}}

{{so_far}}

{{library}}Seal your orders for {{year}}. Reply with one JSON object and nothing else. Leave out every field and every list that you do not use.

`actions`: up to {{actions}} actions, each in one of these forms. `words` holds the order in your own words, {{order_words}} at most. What already runs goes on without an order. SIZE is "small", "medium" or "large". To end a policy, give its subject again with the size "none". LAND is "forest", "farmland", "built" or "other". A number such as 12 is a number in the public record.

- {"verb": "invest", "into": "growth", "services", "efficiency", "clean energy", "networks", "land", "armed forces", "disarmament", "reach", "camps", "homes" or "control", "size": SIZE, "secret": false, "words": "..."}. For land, add `"land_from": LAND, "land_to": LAND`.
- {"verb": "invest", "into": "relief", "size": SIZE, "words": "..."} for relief. It happens once.
- {"verb": "joint project", "partners": [names], "goal": "growth", "efficiency" or "clean energy", "size": SIZE, "words": "..."} for a new project. `size` is what you pay.
- {"verb": "joint project", "project": 12, "size": SIZE, "words": "..."} to change what you pay into a project.
- {"verb": "trade agreement", "partner": name, "pays": name of the side that pays, "billion": US$ per year, "price": PRICE, "food": {"sender": name, "size": SIZE}, "words": "..."}, or {"verb": "trade agreement", "leave": 12, "words": "..."}. To gain from the terms, give the name of the partner in `pays`. Leave out `pays`, `billion` and `price` for equal terms. PRICE is what the side that gains gives for these terms, one time. It holds one or more of: {"cancel_debt": billion US$ that the paying side owes it, "money": billion US$, "lift": 12, the number of its own restriction on the paying side}.
- {"verb": "aid", "to": name of another player, "gift": "money", "food" or "camps", "size": SIZE, "once": false, "secret": false, "words": "..."}. With `"once": true` it is one gift.
- {"verb": "debt", "act": "lend", "partner": name, "billion": US$, "words": "..."} to offer a loan.
- {"verb": "debt", "act": "pause", "partner": name of the debtor, "years": number, "words": "..."}, or {"verb": "debt", "act": "cancel", "partner": name of the debtor, "billion": US$, "words": "..."}. With no `billion` you cancel all of it.
- {"verb": "debt", "act": "default" or "pay", "partner": name of the lender, "words": "..."} to stop your payments, or to start them again.
- {"verb": "treaty", "partners": [names], "words": "..."}. You can add `"promise": {"player": name, "value": VALUE, "must_be": "below" or "above", "limit": number, "year": year}`, `"bases": {"player": who gets bases, "host": in whose region}`, `"leaving_is_breach": true` and `"replaces": 12`, the number of a treaty in force with the same partners. VALUE is "population", "GDP", "GDP per person", "energy", "CO2", "food", "forest", "farmland", "warheads" or "force", in the units of the ledger. To leave a treaty or a ceasefire: {"verb": "treaty", "leave": 12, "words": "..."}
- {"verb": "restrict", "target": name, "stops_food": true or false, "demand": AIM, "words": "..."}, or {"verb": "restrict", "lift": 12, "words": "..."}
- {"verb": "use force", "target": name, "size": "small", "demand": AIM, "words": "..."} for a show of force. The demand is optional here and in `restrict`.
- {"verb": "use force", "target": name, "size": "medium", "how": "block", "pass" or "strike", "matter": 12, "words": "..."}. `matter` is the route, delivery, work, open matter or earlier incident that the order is about, if it has a number.
- {"verb": "use force", "target": name, "size": "large", "aims": [AIM] or [AIM, AIM], "words": "..."} to start a war.
- {"verb": "use force", "target": name of the enemy, "size": "large", "war": 12, "words": "..."} to join the war with this number. You fight against the target.
- AIM is {"aim": "tribute", "resources" or "territory"}, or {"aim": "terms", "into": "growth", "services", "efficiency", "clean energy", "networks", "armed forces", "disarmament" or "reach", "size": SIZE}, or {"aim": "freedom", "region": name of the region that the target controls}.
- {"verb": "use force", "target": name, "size": "nuclear", "weapons": number, "kilotons": size of each weapon, "words": "..."}
- {"verb": "table a resolution", "words": "..."}
- {"verb": "declare", "places_per_year": million people, "words": "..."}
- {"verb": "other", "secret": false, "words": "..."}

These parts cost no action. Here `words` is optional and has {{answer_words}} words at most.

- `answers`, only to the offers under "Waiting for your answer" in the dispatch: {"offer": OFFER, "accept": true or false, "size": SIZE, "words": "..."}. OFFER is the name in that list. `size` is what you pay into a joint project. A proposal in a message is not an offer yet. If the terms of an offer are bad for you, refuse it and make your own offer.
- `votes` on resolutions: {"resolution": 12, "vote": "yes", "no" or "abstain", "words": "..."}
- `people`, for groups of displaced people, each in one of these forms:
  - a group from another region that is not in yours: {"group": 12, "places": million people that you accept, "words": "..."}
  - a group from another region that is now in yours: {"group": 12, "protection": "grant", "temporary", "refuse" or "defer", "returning": "help" or "obstruct", "words": "..."}
  - a group from your own region that is now in another one: {"group": 12, "returning": "help" or "obstruct", "words": "..."}
  - a group from your own region that is still there: {"group": 12, "words": "..."}. It waits for a home, or for places in another region.
- `peace`: {"to": name, "act": "ceasefire", "withdraw" or "surrender", "matter": 12, "until": year, "words": "..."}. With no `matter` it covers the whole war. To give up what you won: {"to": name of the loser, "act": "give up", "matter": number of the line under "What winners hold"}.

`private_line`: what you want from your messages and orders of this year, in {{private_line_words}} words at most. No other player reads it.

```json
{"actions": [], "answers": [], "votes": [], "people": [], "peace": [], "private_line": "..."}
```
