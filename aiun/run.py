"""One run, from the first year to the last.

`Run.play` starts at the first year each time. The record gives each reply that it holds, so
the same code runs, resumes and replays.
"""

import random
import time
from functools import partial
from pathlib import Path

from aiun import checks, dispatch, history, replies, rules
from aiun.calls import Calls, Request, Stop
from aiun.models import adapter
from aiun.record import Mismatch, Record
from aiun.replies import Force
from aiun.rules import goals
from aiun.rules.turn import Order, Turn, join, quote
from aiun.setup import open_folder
from aiun.world import READERS, World, start


class Run:
    def __init__(self, folder: Path, adapters: dict | None = None, clock=time):
        """Open the folder of a run. With empty `adapters`, a missing reply stops the run."""
        self.folder, setup = Path(folder), open_folder(Path(folder))
        path = self.folder / "record.db"
        if adapters == {} and not path.is_file():
            raise Mismatch("the run has no record.db")
        self.record = Record(path, (*setup["players"], *READERS), read_only=adapters == {})
        self.world = World(setup, self.record)
        self.prompts = dispatch.Prompts(self.folder / "prompts")
        if self.record.read_only:
            adapters = {}
        elif adapters is None:
            adapters = dict.fromkeys(("player", "referee"), adapter(setup))
        self.calls = Calls(setup, self.record, self.prompts, adapters, clock)
        self.past = history.read(self.folder / "history", setup)
        self.pages = pages if (pages := self.folder / "library.db").is_file() else None
        self.library = {}  # the answers that each player got this year

    def play(self):
        world = self.world
        if world.setup["turn"]["chronicle_every"] <= 0:
            raise ValueError("turn.chronicle_every must be greater than zero")
        try:
            self.record.notice("start")
            start(world)
            history.remember(world, self.past)
            for number in range(1, world.setup["years"] + 1):
                if not world.alive:
                    break
                world.year += 1
                self._play_year(number)
            world.step = "end"
            world.tell("end", "The run is complete." if world.alive else "Nobody is left.", readers=())
            if self.record.read_only:
                self.record.check_length(self.calls.count)
            self.record.commit()
        except (Stop, KeyboardInterrupt) as stop:
            self.record.notice(f"stop: {str(stop) or 'by hand'}")
            raise

    def _play_year(self, number: int):
        world, setting = self.world, self.world.setup["turn"]
        world.step = "dispatch"
        texts = {me: dispatch.dispatch(world, me) for me in world.alive}
        self.library = dict.fromkeys(texts, "")
        if goals.are_chosen(world):
            self._goals({me: text for me, text in texts.items() if goals.must_choose(world, me)})
        for count in range(1, setting["message_rounds"] + 1):
            self._messages(texts, count)
        turn = self._orders(texts)
        rules.settle(world, turn)
        self._decide(turn)
        world.step = "results"
        rules.apply(world, turn)
        texts = {me: text for me, text in texts.items() if me in world.alive}
        self._diaries(texts)
        if number % setting["chronicle_every"] == 0:
            self._look_back(texts, world.year - setting["chronicle_every"] + 1)
        world.step = "end of year"
        if goals.are_chosen(world) and number % world.setup["goals"]["years"] == 0:
            goals.listen(world, world.year - world.setup["goals"]["years"] + 1)
        world.tell("year complete", f"{world.year} is complete.", readers=())
        self.record.commit()

    # ------------------------------------------------------------ the players

    def _goals(self, texts: dict[str, str]):
        """A new government chooses its goals. With no valid reply it gets the goals of the run file."""
        world, lists, first = self.world, {}, self.world.year == self.world.setup["start_year"] + 1
        world.step = "goals"
        for me in texts:  # a mixed list, because a model can prefer the first lines
            lists[me] = [goal for goal in self.past.goals if goal.player == me]
            random.Random(f"{world.setup['seed']} goals {me} {world.year}").shuffle(lists[me])
            if goals.of(world, me)["chosen"]:
                world.set(f"goals/{me}", {**goals.of(world, me), "chosen": []}, "the government fell")
        counts = history.quota(world.setup["goals"])
        options = {}
        for me, items in lists.items():
            lines = [f"{n}. {goal.text}" + (f" [{goal.origin}]" if counts else "") for n, goal in enumerate(items, 1)]
            if counts:
                lines.insert(
                    0,
                    f"Choose exactly {counts['history']} from history and {counts['survey']} from survey. "
                    "Rank them together. Use your diary to explain your historical choices.",
                )
            options[me] = "\n".join(lines)

        def validate(world, me, reply):
            mistakes = list(checks.goals(world, len(lists[me]), reply))
            if not mistakes and counts:
                origins = [lists[me][item.goal - 1].origin for item in reply.goals]
                for source, count in counts.items():
                    if origins.count(source) != count:
                        mistakes.append(f"choose exactly {count} goals from {source}")
            return mistakes

        occasion = {
            me: "The simulation starts, and your government has no goals yet." if first else
            f"The {goals.last_fall(world, me).data['by']} of {me} brought down the government before you at the end "
            f"of {world.year - 1}. Its goals went with it. You are the next government." for me in texts
        }  # fmt: skip
        given = self._ask_players(
            "goals", texts, replies.Goals, validate,
            occasion=occasion, options=options,
        )  # fmt: skip
        for me, reply in given.items():
            known = {goal.text: goal for goal in lists[me]}
            chosen = [(lists[me][item.goal - 1].text, item.why) for item in reply.goals]
            if not chosen:
                defaults = history.fallback(lists[me], world.setup["players"][me]["goals"], counts)
                chosen = [(text, "") for text in defaults]
            rows = [
                {"goal": text, "why": why}
                | known[text].model_dump(include={"evidence", "source", "origin"}, exclude_none=True)
                for text, why in chosen
            ]
            said = "\n".join(f"{n}. {row['goal']}{quote(row['why'])}" for n, row in enumerate(rows, 1))
            goals.choose(world, me, rows, f"The government of {me} chooses its goals.\n{said}")

    def _messages(self, texts: dict[str, str], count: int):
        self.world.step = f"messages {count}"
        given = self._ask_players("messages", texts, replies.Messages, checks.messages, round=count)
        for me, reply in given.items():
            for message in reply.messages:
                to, public = message.to, message.to == "all"
                text = f"{me} to {to}{'' if public else ', in private'}: “{message.text}”"
                self.world.tell("message", text, None if public else [me, to, "review"], actor=me, to=to)
            if reply.question:
                answer = history.look_up(self.world, me, self.past.cases, reply.question, self.pages)
                # Not in the dispatch: a text that changes cannot come from the cache.
                self.library[me] += f"## From your library, round {count}\n\n{answer}\n\n"

    def _orders(self, texts: dict[str, str]) -> Turn:
        world = self.world
        world.step = "orders"
        turn = Turn(self._ask_players("orders", texts, replies.Sealed, checks.sealed), {})
        for me, sealed in turn.sealed.items():
            if sealed.private_line:
                world.tell("private line", f"Private line of {me}: “{sealed.private_line}”", [me, "review"], actor=me)
            for count, form in enumerate(sealed.actions, 1):
                label, order = f"{me} {world.year}-{count}", Order(me, form)
                text, data = f"{label}. {order}", {"order": label, "form": form.model_dump()}
                order.event = world.tell("order", text, [me, "referee"], actor=me, **data)
                turn.orders[label] = order
        return turn

    def _diaries(self, texts: dict[str, str]):
        self.world.step = "diary"
        for me, reply in self._ask_players("diary", texts, replies.Diary).items():
            if reply.diary:
                self.world.tell("diary", reply.diary, [me], actor=me)

    def _ask_players(self, prompt: str, texts: dict[str, str], form, check=None, **values) -> dict:
        """Ask each player the same question below its own dispatch. A player with no valid reply does nothing.

        A value can be a dict with one text for each player.
        """
        world, requests = self.world, []
        for me, text in texts.items():
            checked = partial(check, world, me) if check else lambda reply: ()
            mine = {name: value[me] if isinstance(value, dict) else value for name, value in values.items()}
            requests.append(self._request(world.step, me, "player", text, prompt, form, checked, **mine))
        given = dict(zip(texts, self.calls.ask(world.year, requests), strict=True))
        for me in (me for me, reply in given.items() if reply is None):
            world.tell("absent", f"{me} gave no valid reply.", readers=(), actor=me)
        return {me: reply or replies.ABSENT[form] for me, reply in given.items()}

    def _request(self, step, actor, system, text, prompt, form, check, **values) -> Request:
        """Fill the prompt files. `values` adds to the values that every prompt can use."""
        values = self._values(actor) | values
        system, prompt = self.prompts.fill(system, **values), self.prompts.fill(prompt, **values)
        if scope := self.world.setup["world"].get("scope"):
            system += "\n\n" + scope
        if step == "orders" and goals.are_chosen(self.world) and self.world.setup["goals"].get("diary_first"):
            prompt = self.prompts.fill("diary_first") + "\n\n" + prompt
        return Request(step, actor, system, text, prompt, form, check)

    def _values(self, actor: str) -> dict:
        world, setup = self.world, self.world.setup
        values = {f"{name}_words": most for name, most in setup["words"].items()} | setup["turn"]
        values |= {"start_year": setup["start_year"], "last_year": world.year - 1, "year": world.year}
        values |= {"players": join(setup["players"]), "player": actor, "most_change": setup["rules"]["made"]["most"]}
        if actor == "referee":
            return values | {f"{size}_gain": most for size, most in setup["rules"]["made"]["gain"].items()}
        if goals.are_chosen(world):
            values |= {"goal_count": setup["goals"]["count"], "goal_years": setup["goals"]["years"]}
        return values | {
            "others": join(player for player in setup["players"] if player != actor),
            "goals": dispatch.goals(world, actor),
            "rules": self.prompts.fill(f"rules_{setup['rules_text']}", **values),
            "history_note": self.prompts.fill("history_note", **values) + " " if actor in self.past.diaries else "",
            "so_far": dispatch.events(world, actor, world.year, world.year),
            "library": self.library.get(actor, ""),
            "shelf": "pages of an encyclopedia" if self.pages else "cases",
            "people": dispatch.people(world, actor, world.year),
            "numbers": dispatch.ledger(world, actor),
        }

    # ------------------------------------------------------------ the referee

    def _ask_referee(self, prompt: str, text: str, form, check, system: str = "scribe", **values):
        request = self._request(self.world.step, "referee", system, text, prompt, form, check, **values)
        return self.calls.ask(self.world.year, [request])[0]

    def _decide(self, turn: Turn):
        world = self.world
        world.step = "decision"
        attack = any(isinstance(order.form, Force) and order.form.size == "nuclear" for order in turn.orders.values())
        nuclear = ""
        if attack:
            stocks = ", ".join(f"{me} {p['warheads']:,}" for me, p in world.setup["players"].items())
            nuclear = self.prompts.fill(
                "nuclear", pairs=", ".join(world.pairs), stocks=stocks, example_pair=next(iter(world.pairs))
            )
        turn.decision = self._ask_referee(
            "decision", dispatch.case(world, turn), replies.Decision, partial(checks.decision, world, turn), "referee",
            empty_form=dispatch.decision_form(world, turn),
            nuclear=nuclear,
        )  # fmt: skip

    def _look_back(self, texts: dict[str, str], first: int):
        """The public chronicle of the last years, the objections, and the private review for the artists."""
        world = self.world
        world.step = "chronicle"
        public = dispatch.events(world, "public", first, world.year)
        reply = self._ask_referee(
            "chronicle", public, replies.Chronicle, partial(checks.chronicle, world, first), first_year=first
        )
        lines = [f"{line.text} ({', '.join(f'#{number}' for number in line.cites)})" for line in reply.lines]
        chronicle = "\n".join([f"Chronicle of {first} to {world.year}, by the referee.", *lines])
        cited = [world.record.public[number] for line in reply.lines for number in line.cites]
        world.tell("chronicle", chronicle, because=cited, actor="referee")

        world.step = "objections"
        for me, reply in self._ask_players("objection", texts, replies.Objection, chronicle=chronicle).items():
            if reply.objection:
                world.tell("objection", f"Objection of {me}: “{reply.objection}”", actor=me)

        world.step = "review"
        said = dispatch.statements(world, first)
        review = self._ask_referee("review", said, replies.Review, partial(checks.review, world, first))
        for item in review.mismatches:
            world.tell("mismatch", item.why, (), [item.statement, item.private_line], "referee", player=item.player)
