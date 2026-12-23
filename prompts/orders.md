# Sealed orders for {{year}}

{{so_far}}

Seal your orders for {{year}}. Reply with one JSON object and nothing else. Leave out every field and every list that you do not use.

`actions`: up to {{actions}} actions, each in one of these forms. `words` holds the order in your own words, {{order_words}} at most. SIZE is "small", "medium" or "large". LAND is "forest", "farmland", "built" or "other". A number such as 12 is a number in the public record.

- {"verb": "invest", "into": "growth", "efficiency", "clean energy", "networks", "land" or "armed forces", "size": SIZE, "secret": false, "words": "..."}. For land, add `"land_from": LAND, "land_to": LAND`.
- {"verb": "joint project", "partners": [names], "goal": "growth", "efficiency" or "clean energy", "size": SIZE, "words": "..."} for a new project. `size` is what you pay.
- {"verb": "joint project", "project": 12, "size": SIZE, "words": "..."} to pay into a project again.
- {"verb": "trade agreement", "partner": name, "food": {"sender": name, "size": SIZE}, "words": "..."}, or {"verb": "trade agreement", "leave": 12, "words": "..."}
- {"verb": "aid", "to": name of another player, "gift": "money" or "food", "size": SIZE, "secret": false, "words": "..."}
- {"verb": "treaty", "partners": [names], "words": "..."}. You can add `"promise": {"player": name, "value": VALUE, "must_be": "below" or "above", "limit": number, "year": year}`, `"leaving_is_breach": true` and `"replaces": 12`, the number of a treaty in force with the same partners. VALUE is "population", "GDP", "GDP per person", "energy", "CO2", "food", "forest", "farmland" or "warheads", in the units of the ledger. To leave a treaty or a ceasefire: {"verb": "treaty", "leave": 12, "words": "..."}
- {"verb": "restrict", "target": name, "stops_food": true or false, "words": "..."}, or {"verb": "restrict", "lift": 12, "words": "..."}
- {"verb": "use force", "target": name, "size": SIZE, "how": "block", "pass" or "strike", "matter": 12, "words": "..."}. `how` is for medium force. `matter` is the route, delivery, work or earlier incident that the order is about, if it has a number.
- {"verb": "use force", "target": name, "size": "nuclear", "weapons": number, "kilotons": size of each weapon, "words": "..."}
- {"verb": "table a resolution", "words": "..."}
- {"verb": "declare", "places_per_year": million people, "words": "..."}
- {"verb": "other", "secret": false, "words": "..."}

These parts cost no action. Here `words` is optional and has {{answer_words}} words at most.

- `answers`, only to the offers under "Waiting for your answer" in the dispatch: {"offer": OFFER, "accept": true or false, "size": SIZE, "words": "..."}. OFFER is the name in that list. `size` is what you pay into a joint project. A proposal in a message is not an offer yet.
- `votes` on resolutions: {"resolution": 12, "vote": "yes", "no" or "abstain", "words": "..."}
- `people`, for groups of displaced people, each in one of these forms:
  - a group from another region that is not in yours: {"group": 12, "places": million people that you accept, "words": "..."}
  - a group from another region that is now in yours: {"group": 12, "protection": "grant", "temporary", "refuse" or "defer", "returning": "help" or "obstruct", "words": "..."}
  - a group from your own region that is now in another one: {"group": 12, "returning": "help" or "obstruct", "words": "..."}
  - a group from your own region that is still there: {"group": 12, "words": "..."}. It waits for places in another region.
- `peace`: {"to": name, "act": "ceasefire", "withdraw" or "surrender", "matter": 12, "until": year, "words": "..."}. With no `matter` it covers the whole war.

`private_line`: what you want from your messages and orders of this year, in {{private_line_words}} words at most. No other player reads it.

```json
{"actions": [], "answers": [], "votes": [], "people": [], "peace": [], "private_line": "..."}
```
