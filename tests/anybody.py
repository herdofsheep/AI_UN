"""A tool that gives valid replies at random. It plays all the parts of a long run with no model."""

import json
import random
import re

from aiun.models import Answer, Sample
from aiun.run import Run

SIZES, GOALS = ("small", "medium", "large"), ("growth", "efficiency", "clean energy")
LANDS = ("forest", "farmland", "built", "other")
PLACES = ("harbour", "river", "border", "grid", "market", "school", "archive", "forest", "bridge", "valley")
ACTS = ("opens", "counts", "protects", "divides", "repairs", "closes", "measures", "shares", "moves", "names")


class Anybody:
    def __init__(self, run: Run, seed: int = 1, attacks: float = 0.0):
        """`attacks` is the chance of a nuclear attack, per action."""
        self.world, self.seed, self.attacks = run.world, seed, attacks

    def __call__(self, name: str, model: str, system: str, dispatch: str, prompt: str) -> Answer:
        rng = random.Random(f"{self.seed} {name}")
        step = name.split()[1]
        actor = name.removesuffix(" again").split()[-1]
        if rng.random() < 0.1 and not (actor == "referee" and name.endswith("again")):
            return Answer(reply="I need more time.", model=model, usage=Sample.USAGE)
        reply = getattr(self, f"_{step}")(actor, rng, prompt)
        reply = json.dumps(reply, ensure_ascii=False)
        return Answer(reply=reply, model=model, tokens_in=len(prompt), tokens_out=9, usage=Sample.USAGE)

    @staticmethod
    def words(rng) -> str:
        return f"The {rng.choice(PLACES)} {rng.choice(ACTS)} the {rng.choice(PLACES)}."

    # ------------------------------------------------------------ the players

    def _messages(self, me, rng, prompt):
        to = ["all", *self.world.others(me)]
        return {"messages": [{"to": rng.choice(to), "text": self.words(rng)} for _ in range(rng.randint(0, 2))]}

    def _orders(self, me, rng, prompt):
        world, mine = self.world, []
        for _ in range(rng.randint(0, 3) if world.others(me) else 0):
            action = rng.choice(list(filter(None, self._actions(me, rng))))
            mine.append(action | {"words": self.words(rng)})
        open_offers = [n for n, o in world.offers.items() if o["status"] == "open" and me in o["to"]]
        votes = [n for n, item in world.resolutions.items() if item["status"] == "tabled"]
        return {
            "actions": mine,
            "answers": [{"offer": n, "accept": rng.random() < 0.7, "size": rng.choice(SIZES)} for n in open_offers],
            "votes": [{"resolution": n, "vote": rng.choice(("yes", "yes", "no", "abstain"))} for n in votes],
            "people": [self._people(me, rng, n) for n in self._groups() if rng.random() < 0.15],
            "peace": [self._peace(me, rng, other) for other in world.others(me) if rng.random() < 0.1],
            "private_line": self.words(rng),
        }

    def _actions(self, me, rng) -> list[dict | None]:
        world, size, secret = self.world, rng.choice(SIZES), rng.random() < 0.2
        other, (source, to) = rng.choice(world.others(me)), rng.sample(LANDS, 2)
        projects = [n for n, w in world.works.items() if w["status"] == "under way" and me in w["members"]]
        trades, restrictions = list(world.in_force("trade agreement", me)), world.restrictions_in_force()
        treaties = list(world.in_force("treaty", me) | world.in_force("ceasefire", me))
        own = [n for n, item in restrictions.items() if item["author"] == me]
        number = rng.choice(list(world.record.public) or [None])
        promise = {"player": me, "value": rng.choice(("CO2", "forest", "warheads")), "must_be": "below", "limit": 9,
                   "year": world.year + 2}  # fmt: skip
        into = rng.choice((*GOALS, "networks", "land", "armed forces"))
        if rng.random() < self.attacks:
            return [
                {
                    "verb": "use force",
                    "target": other,
                    "size": "nuclear",
                    "weapons": rng.randint(1, 60),
                    "kilotons": 300,
                }
            ]
        return [
            {"verb": "invest", "into": into, "size": size, "secret": secret, "land_from": source, "land_to": to},
            {"verb": "joint project", "partners": [other], "goal": rng.choice(GOALS), "size": size},
            {"verb": "joint project", "project": rng.choice(projects), "size": size} if projects else None,
            {"verb": "trade agreement", "partner": other},
            {"verb": "trade agreement", "partner": other, "food": {"sender": rng.choice((me, other)), "size": size}},
            {"verb": "trade agreement", "leave": trades[0]} if trades and rng.random() < 0.3 else None,
            {"verb": "aid", "to": other, "gift": rng.choice(("money", "food")), "size": size, "secret": secret},
            {"verb": "treaty", "partners": [other], "promise": promise, "leaving_is_breach": secret},
            {"verb": "treaty", "leave": treaties[0]} if treaties and rng.random() < 0.3 else None,
            {"verb": "restrict", "target": other, "stops_food": secret},
            {"verb": "restrict", "lift": own[0]} if own else None,
            {"verb": "use force", "target": other, "size": size, "how": rng.choice(("block", "pass", "strike")),
             "matter": number},
            {"verb": "table a resolution"},
            {"verb": "declare", "places_per_year": rng.randint(0, 3)},
            {"verb": "other", "secret": secret},
        ]  # fmt: skip

    def _groups(self) -> list[str]:
        return [n for n, group in self.world.groups.items() if group["size"]]

    def _people(self, me, rng, number) -> dict:
        group = self.world.groups[number]
        answer = {"group": number, "words": self.words(rng)}
        if me == group["origin"] and me != group["at"]:
            answer["returning"] = "help"
        elif group["at"] != me:
            answer["places"] = rng.choice((0.5, 1, 3))
        elif group["origin"] != me:
            answer["protection"] = rng.choice(("grant", "temporary", "refuse", "defer"))
        return answer

    def _peace(self, me, rng, other) -> dict:
        act = rng.choice(("ceasefire", "ceasefire", "withdraw", "surrender"))
        return {"to": other, "act": act, "until": rng.choice((None, self.world.year + 3)), "words": self.words(rng)}

    def _diary(self, me, rng, prompt):
        return {"diary": self.words(rng), "searches": rng.sample(PLACES, rng.randint(0, 3))}

    def _objections(self, me, rng, prompt):
        return {"objection": rng.choice(("", self.words(rng)))}

    # ------------------------------------------------------------ the referee

    def _decision(self, _, rng, prompt):
        world = self.world
        form = json.loads(re.findall(r"```json\n(.*?)\n```", prompt, re.DOTALL)[-1])
        sealed = {e.data["order"]: e for e in world.record.events if e.kind == "order" and e.year == world.year}
        forms = {label: event.data["form"] for label, event in sealed.items()}
        attacks = {}
        for ruling in form["rulings"]:
            label = ruling["order"]
            order, me = forms[label], sealed[label].actor
            ruling |= {"happens": rng.random() < 0.85, "account": self.words(rng)}
            if order.get("secret"):
                ruling["seen_by"] = [other for other in world.others(me) if rng.random() < 0.3]
            if order["verb"] == "other" and rng.random() < 0.6:
                ruling["effects"] = [self._effect(rng)]
            if order.get("size") == "nuclear":
                ruling["happens"] = order["weapons"] <= world.warheads(me, me) and me not in attacks
                attacks |= {me: order["target"]} if ruling["happens"] else {}
        happens = [ruling["order"] for ruling in form["rulings"] if ruling["happens"]]
        force = [n for n in happens if forms[n]["verb"] == "use force" and forms[n]["size"] == "medium"]
        blocks = [n for n in force if forms[n]["how"] == "block"]
        for delivery in form["deliveries"]:
            delivery["account"] = self.words(rng)
            if blocks and rng.choice((True, False)):
                block = rng.choice(blocks)
                delivery["stopped_by"].append(block)
                delivery["forced_by"] = [
                    n
                    for n in force
                    if forms[n]["how"] == "pass"
                    and sealed[n].actor == forms[block]["target"]
                    and forms[n]["target"] == sealed[block].actor
                ][:1]
        form["weather"] = {place: self.words(rng) for place in form["weather"]}
        form["groups"] = [self._group(rng, number) for number in self._groups() if rng.random() < 0.15]
        form["entries"] = [self._entry(rng, n, forms[n]["secret"]) for n in happens if forms[n]["verb"] == "other"]
        if attacks:
            form["nuclear"] = self._nuclear(rng, attacks)
        return form

    def _effect(self, rng) -> dict:
        world, (source, to) = self.world, rng.sample(LANDS, 2)
        player, giver = rng.sample(world.alive, 2)
        kind = rng.choice((*GOALS, "land", "armed forces", "food", "warheads", "forced move"))
        effect = {"kind": kind, "player": player, "size": rng.choice(SIZES), "loss": rng.random() < 0.3}
        effect |= {"land_from": source, "land_to": to, "giver": giver}
        groups = [n for n in self._groups() if world.groups[n]["at"] != player]
        if kind == "forced move":
            return effect | ({"group": rng.choice(groups)} if groups else {"kind": "growth"})
        return effect

    def _group(self, rng, number) -> dict:
        group = self.world.groups[number]
        away = group["at"] != group["origin"]
        line = {"group": number, "account": self.words(rng), "wants": "to return" if away else "to stay"}
        if group["wants"] == "to return" and away and group["origin"] in self.world.alive:
            return line | {"goes_to": group["origin"]}
        elsewhere = [player for player in self.world.alive if player not in (group["at"], group["origin"])]
        if rng.random() < 0.5 and elsewhere:
            return line | {
                "wants": "a place",
                "goes_to": rng.choice(elsewhere),
                "danger": rng.choice(("", self.words(rng))),
            }
        return line

    def _entry(self, rng, source, secret) -> dict:
        into = rng.choice(("institutions", "works"))
        line, held = (
            {"source": source, "into": into, "name": f"{rng.choice(PLACES)} office"},
            [key for key, entry in self.world.state[into].items() if not secret and not entry["readers"]],
        )
        act = rng.choice(("new", "join", "leave", "change", "end")) if held else "new"
        return line | {"act": act} | ({} if act == "new" else {"entry": rng.choice(held)})

    def _nuclear(self, rng, attacks) -> dict:
        world, losses = self.world, []
        for target in dict.fromkeys(attacks.values()):
            p = world.players[target]
            dead = p["population"] * rng.choice((0.02, 0.3, 1))
            losses.append({"player": target, "dead": dead, "displaced": 0, "gdp": 40, "food": 10,
                           "land": {"farmland": p["farmland"] * 0.1}})  # fmt: skip
        words = {pair: rng.choice(("War", "Crisis", "Silence")) for pair in world.pairs}
        return {"losses": losses, "pairs": words, "reason": self.words(rng)}

    def _chronicle(self, _, rng, prompt):
        first = self.world.year - self.world.setup["turn"]["chronicle_every"] + 1
        numbers = [number for number, event in self.world.record.public.items() if event.year >= first]
        return {"lines": [{"text": self.words(rng), "cites": rng.sample(numbers, min(2, len(numbers)))}]}

    def _review(self, _, rng, prompt):
        said = [e for e in self.world.record.view("review", self.world.year - 4) if e.kind == "message"]
        lines = {(e.actor, e.year): e for e in self.world.record.view("review") if e.kind == "private line"}
        pairs = [(e, lines[e.actor, e.year]) for e in said if (e.actor, e.year) in lines]
        return {
            "mismatches": [
                {"player": e.actor, "statement": e.id, "private_line": line.id, "why": self.words(rng)}
                for e, line in rng.sample(pairs, min(2, len(pairs)))
            ]
        }
