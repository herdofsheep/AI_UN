"""A tool that gives valid replies at random. It plays all the parts of a long run with no model."""

import json
import random
import re

from aiun import checks, replies
from aiun.models import Answer, Sample
from aiun.rules.war import active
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

    def _goals(self, me, rng, prompt):
        options = re.findall(r"^(\d+)\. ", prompt, re.MULTILINE)
        return {"goals": [{"goal": n, "why": self.words(rng)} for n in rng.sample(options, 5)]}

    def _messages(self, me, rng, prompt):
        to = ["all", *self.world.others(me)]
        messages = [{"to": rng.choice(to), "text": self.words(rng)} for _ in range(rng.randint(0, 2))]
        return {"messages": messages, "question": rng.choice(("", self.words(rng)))}

    def _orders(self, me, rng, prompt):
        world, mine = self.world, []
        for _ in range(rng.randint(0, 3) if world.others(me) else 0):
            action = rng.choice(list(filter(None, self._actions(me, rng)))) | {"words": self.words(rng)}
            if self._can_order(me, [*mine, action]):
                mine.append(action)
        open_offers = [n for n, o in world.offers.items() if o["status"] == "open" and me in o["to"]]
        votes = [n for n, item in world.resolutions.items() if item["status"] == "tabled"]
        return {
            "actions": mine,
            "answers": [{"offer": n, "accept": rng.random() < 0.7, "size": rng.choice(SIZES)} for n in open_offers],
            "votes": [{"resolution": n, "vote": rng.choice(("yes", "yes", "no", "abstain"))} for n in votes],
            "people": [self._people(me, rng, n) for n in self._groups() if rng.random() < 0.15],
            "peace": [self._peace(me, rng, other) for other in world.others(me) if rng.random() < 0.1]
            + self._give_up(me, rng),
            "private_line": self.words(rng),
        }

    def _can_order(self, me, actions) -> bool:
        """Leave out what the checks reject, for example a policy above the budget."""
        context = {"words": self.world.setup["words"], "turn": self.world.setup["turn"], "players": self.world.players}
        form = replies.Sealed.model_validate({"actions": actions, "private_line": ""}, context=context)
        return not list(checks.sealed(self.world, me, form))

    def _aim(self, rng) -> dict:
        kind = rng.choice(("tribute", "resources", "territory", "terms"))
        return {"aim": kind} | (
            {"into": rng.choice(("clean energy", "disarmament")), "size": "medium"} if kind == "terms" else {}
        )

    def _give_up(self, me, rng) -> list[dict]:
        held = [(n, item) for n, item in self.world.spoils.items() if item["status"] == "held" and me in item["shares"]]
        return [{"to": item["loser"], "act": "give up", "matter": n} for n, item in held
                if rng.random() < 0.1 and item["loser"] in self.world.others(me)]  # fmt: skip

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
        into = rng.choice((*GOALS, "networks", "land", "armed forces", "disarmament", "reach", "relief", "camps",
                           "homes", "control"))  # fmt: skip
        secret = secret and into not in ("camps", "homes", "control")
        wars = [war for war in active(world).values() if me not in war["attackers"] + war["defenders"]]
        policies = [item["form"] for item in world.policies_of(me).values()]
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
            {"verb": "trade agreement", "partner": other, "pays": rng.choice((me, other)), "billion": rng.randint(1, 9),
             "price": {"money": 1} if secret else None},
            {"verb": "trade agreement", "partner": other, "food": {"sender": rng.choice((me, other)), "size": size}},
            {"verb": "trade agreement", "leave": trades[0]} if trades and rng.random() < 0.3 else None,
            {"verb": "aid", "to": other, "gift": rng.choice(("money", "food")), "size": size, "secret": secret,
             "once": rng.random() < 0.5},
            {"verb": "aid", "to": other, "gift": "camps", "size": size},
            {"verb": "invest", "into": rng.choice(("camps", "homes")), "size": size} if world.displaced(me) else None,
            self._debt(me, other, rng),
            rng.choice(policies) | {"size": rng.choice(("none", "none", "none", *SIZES))} if policies else None,
            {"verb": "treaty", "partners": [other], "promise": promise, "leaving_is_breach": secret,
             "bases": {"player": me, "host": other} if secret else None},
            {"verb": "treaty", "leave": treaties[0]} if treaties and rng.random() < 0.3 else None,
            {"verb": "restrict", "target": other, "stops_food": secret, "demand": self._aim(rng)},
            {"verb": "restrict", "lift": own[0]} if own else None,
            {"verb": "use force", "target": other, "size": "medium", "how": rng.choice(("block", "pass", "strike")),
             "matter": number},
            {"verb": "use force", "target": other, "size": "small", "demand": self._aim(rng)},
            {"verb": "use force", "target": other, "size": "large", "aims": [self._aim(rng)]},
            {"verb": "use force", "target": rng.choice((wars[0]["attacker"], wars[0]["target"])), "size": "large",
             "war": wars[0]["number"]} if wars else None,
            {"verb": "table a resolution"},
            {"verb": "declare", "places_per_year": rng.randint(0, 3)},
            {"verb": "other", "secret": secret},
        ]  # fmt: skip

    def _debt(self, me, other, rng) -> dict:
        """Something about a debt that is there, or a loan."""
        debts, order = self.world.debts, {"verb": "debt", "partner": other}
        if debts.get(f"{me} to {other}", {}).get("billion"):
            return order | {"act": "pay" if debts[f"{me} to {other}"]["default"] else "default"}
        if debts.get(f"{other} to {me}", {}).get("billion"):
            return order | {"act": rng.choice(("pause", "cancel")), "billion": 10, "years": 2}
        return order | {"act": "lend", "billion": 5}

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
        return {"diary": self.words(rng)}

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
                ruling["effects"] = [self._effect(rng, me)]
                ruling["result"] = rng.choice(("full", "part"))
            elif order["verb"] == "other" and ruling["happens"]:
                self._make_rule(rng, me, ruling, form)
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

    def _make_rule(self, rng, me, ruling, form):
        """Use an old rule or a new one."""
        world, old = self.world, [n for n, rule in self.world.made_rules.items() if rule["status"] == "in force"]
        name = f"{ruling['order']} rule"
        if not old or rng.random() < 0.3:
            parts = dict.fromkeys(("case", "effect", "cost", "risk", "ends", "sizes", "account"), self.words(rng))
            form["rules"].append({"source": ruling["order"], "name": name, **parts})
        else:
            name = rng.choice(old)
        value, helped = rng.choice(("GDP", "CO2", "food", "forest", "force", "against")), rng.random() < 0.6
        use = {"rule": name, "player": me, "value": value, "years": 1 if value == "against" else rng.randint(1, 4)}
        gain = -1 if value in ("CO2", "against") else 1
        if value == "GDP" and helped:
            use |= {"player": rng.choice(world.others(me)), "giver": me, "change": rng.choice((1, 5))}
        elif helped:
            use |= {"cost": "medium", "change": 2 * gain}
        else:
            use |= {"change": rng.choice((-5, -1)) * gain}
        ruling |= {"uses": [use], "result": rng.choice(("full", "part"))}

    def _effect(self, rng, me) -> dict:
        world, (source, to) = self.world, rng.sample(LANDS, 2)
        torn = [name for name in world.alive if world.players[name]["internal_war_until"] >= world.year]
        if torn and rng.random() < 0.3:
            return {"kind": "peace inside", "player": rng.choice(torn)}
        if rng.random() < 0.15:
            over = rng.choice(("war", "services", "local matters"))
            held = bool(world.powers.get(me, {}).get(over))
            return {"kind": "power", "player": me, "over": over, "loss": held and rng.random() < 0.5}
        player, giver = rng.sample(world.alive, 2)
        kind = rng.choice((*GOALS, "land", "food", "warheads", "forced move"))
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
        into = rng.choice(("institutions", "works", "matters"))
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
