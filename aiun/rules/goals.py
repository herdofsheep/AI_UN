"""What each government wants. DESIGN.md, "Goals".

With `fixed`, the run file gives five goals and nothing changes them. With `chosen`, each government
chooses its goals from the list of its region, and a government that falls takes its goals with it.
Every few years the people and the rich can demand something because of what happened to them. The rules
below decide this, and no model does. A demand stands before the goals of the government.
"""

from collections import Counter

from aiun.rules import policies, war
from aiun.world import World

# For each side: a cause, what they then demand, and the cause in words. The most urgent comes first.
# A cause of Rule 11 has the same name there.
DEMANDS = {
    "people": {
        "a long war": ("End the war", "a long war"),
        "the rule of others": ("Be free from the rule of others", "what others hold in the region"),
        "a war inside the region": ("End the war inside the region", "the people it kills and drives away"),
        "hunger": ("End hunger", "hunger in these years"),
        "people with no home": ("Find homes for the people who lost theirs", "the many who still wait for a home"),
        "a large disaster": ("Protect people from storms, floods and droughts", "a large disaster"),
        "the quality of life": ("Give people back the life that they had", "a lower quality of life"),
        "police and censorship": ("Free the prisoners and the press", "police and censorship"),
        "a smaller share for the poorer half": ("Give the poorer half a fairer share", "a smaller share of all income"),
        "newcomers": ("Limit the number of newcomers", "the many who came from other regions"),
    },
    "rich": {
        "services": ("Pay less for services", "what services cost them"),
        "their income": ("Make the income of the rich grow again", "the slow growth of their income"),
    },
}


def are_chosen(world: World) -> bool:
    return world.setup.get("goals", {}).get("way") == "chosen"  # an older run has no such setting


def of(world: World, me: str) -> dict:
    """The goals that this government chose, and what its people and its rich demand now."""
    return world.state.get("goals", {}).get(me, {"chosen": [], "demands": []})


def in_force(state: dict, most: int) -> list[dict]:
    """The demands, and then the goals of the government. The last ones wait if there are too many."""
    demanded = {item["goal"] for item in state["demands"]}
    return [*state["demands"], *(item for item in state["chosen"] if item["goal"] not in demanded)][:most]


def last_fall(world: World, me: str):
    """The fall of the government before this one, if it happened last year."""
    falls = (e for e in world.record.events if e.kind == "fall" and e.year == world.year - 1)
    return next((event for event in falls if event.data["player"] == me), None)


def must_choose(world: World, me: str) -> bool:
    """True for a government in its first year."""
    return bool(last_fall(world, me)) or not of(world, me)["chosen"]


def choose(world: World, me: str, goals: list[dict], text: str):
    event = world.tell("goals", text, [me], actor=me, goals=goals)
    chosen = [{"goal": item["goal"], "since": world.year} for item in goals]
    world.set(f"goals/{me}", {**of(world, me), "chosen": chosen}, "the choice of the government", [event])


def listen(world: World, first: int):
    """What the people and the rich of each region demand after the years from `first` to now."""
    for me in world.alive:
        before, demands, said = {item["goal"]: item for item in of(world, me)["demands"]}, [], []
        for who, known in DEMANDS.items():
            causes = _causes(world, me, first, who)
            found = [known[cause] for cause in known if cause in causes][: world.setup["goals"]["demands"][who]]
            demands += [before.get(goal) or {"goal": goal, "since": world.year, "cause": cause, "by": who}
                        for goal, cause in found]  # fmt: skip
            now = "; ".join(f"{goal}, because of {cause}" for goal, cause in found)
            said += [f"The {who} of {me} demand: {now}."] if now else []
        if demands == [*before.values()]:
            continue
        text = " ".join(said) or f"Nobody in {me} demands anything any more."
        event = world.tell("demands", text, [me], player=me, demands=demands)
        world.set(f"goals/{me}", {**of(world, me), "demands": demands}, "the demands of the region", [event])


def _causes(world: World, me: str, first: int, who: str) -> set[str]:
    """What happened to the people or to the rich in these years, if it was large enough for a demand."""
    rule, events = world.setup["goals"], [event for event in world.record.events if event.year >= first]
    points = Counter()
    for event in events:
        if event.kind == who and event.data["player"] == me:
            points.update(event.data["causes"])
    causes = {cause for cause, sum_ in points.items() if sum_ >= rule["points"]}
    if who == "rich":
        if "their income" in causes and policies.size_of(world, me, "services", "cost"):
            causes.add("services")
        return causes
    if not any(me in item["attackers"] + item["defenders"] for item in war.active(world).values()):
        causes.discard("a long war")  # the war is over
    if not world.spoils_from(me):
        causes.discard("the rule of others")
    if world.players[me]["internal_war_until"] >= world.year:
        causes.add("a war inside the region")
    if any(e.kind == "climate event" and e.data["player"] == me and e.data["size"] != "minor" for e in events):
        causes.add("a large disaster")
    if world.players[me]["share"] < world.ledgers[first - 1][me]["share"] * (1 - rule["share"] / 100):
        causes.add("a smaller share for the poorer half")
    return causes
