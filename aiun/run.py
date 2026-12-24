"""One run, from the first year to the last.

`Run.play` starts at the first year each time. The record gives each reply that it holds, so
the same code runs, resumes and replays.
"""

import time
from functools import partial
from pathlib import Path

from aiun import checks, dispatch, history, replies, rules
from aiun.calls import Calls, Request, Stop
from aiun.models import adapter
from aiun.record import Mismatch, Record
from aiun.replies import Force
from aiun.rules.turn import Order, Turn, join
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
        self.histories: dict[str, replies.History] = {}

    def play(self):
        world = self.world
        if world.setup["turn"]["chronicle_every"] <= 0:
            raise ValueError("turn.chronicle_every must be greater than zero")
        try:
            self.record.notice("start")
            start(world)
            # Check copied inputs before we spend a call. Keep them out of the first turn.
            copied = {}
            if world.setup["history"] and world.setup["years"] > 1:
                copied = {me: self._read_history(me) for me in world.alive}
            for number in range(1, world.setup["years"] + 1):
                if not world.alive:
                    break
                world.year += 1
                if number == 2:
                    self._open_histories(copied)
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
        texts = {me: dispatch.dispatch(world, me, self._library(me)) for me in world.alive}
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
        world.tell("year complete", f"{world.year} is complete.", readers=())
        self.record.commit()

    # ------------------------------------------------------------ the players

    def _messages(self, texts: dict[str, str], count: int):
        self.world.step = f"messages {count}"
        given = self._ask_players("messages", texts, replies.Messages, checks.messages, round=count)
        for me, reply in given.items():
            for message in reply.messages:
                to, public = message.to, message.to == "all"
                text = f"{me} to {to}{'' if public else ', in private'}: “{message.text}”"
                self.world.tell("message", text, None if public else [me, to, "review"], actor=me, to=to)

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
            if reply.diary or reply.searches:
                self.world.tell("diary", reply.diary, [me], actor=me, searches=reply.searches)

    def _ask_players(self, prompt: str, texts: dict[str, str], form, check=None, **values) -> dict:
        """Ask each player the same question below its own dispatch. A player with no valid reply does nothing."""
        world, requests = self.world, []
        for me, text in texts.items():
            checked = partial(check, world, me) if check else lambda reply: ()
            requests.append(self._request(world.step, me, "player", text, prompt, form, checked, **values))
        given = dict(zip(texts, self.calls.ask(world.year, requests), strict=True))
        for me in (me for me, reply in given.items() if reply is None):
            world.tell("absent", f"{me} gave no valid reply.", readers=(), actor=me)
        return {me: reply or replies.ABSENT[form] for me, reply in given.items()}

    def _request(self, step, actor, system, text, prompt, form, check, **values) -> Request:
        """Fill the prompt files. `values` adds to the values that every prompt can use."""
        values = self._values(actor) | values
        system, prompt = self.prompts.fill(system, **values), self.prompts.fill(prompt, **values)
        return Request(step, actor, system, text, prompt, form, check)

    def _values(self, actor: str) -> dict:
        world, setup, known = self.world, self.world.setup, self.histories.get(actor)
        values = {f"{name}_words": most for name, most in setup["words"].items()} | setup["turn"]
        values |= {"start_year": setup["start_year"], "last_year": world.year - 1, "year": world.year}
        values |= {"players": join(setup["players"]), "player": actor, "most_change": setup["rules"]["made"]["most"]}
        if actor == "referee":
            return values
        goals = "\n".join(f"{n}. {goal}" for n, goal in enumerate(setup["players"][actor]["goals"], 1))
        return values | {
            "others": join(player for player in setup["players"] if player != actor),
            "goals": f"## Goals of {actor}\n\n{goals}" if goals else "",
            "history": known.summary if known else "",
            "history_note": self.prompts.fill("history_note", **values) + " " if known else "",
            "so_far": dispatch.events(world, actor, world.year, world.year),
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
        turn.decision = self._ask_referee(
            "decision", dispatch.case(world, turn), replies.Decision, partial(checks.decision, world, turn), "referee",
            empty_form=dispatch.decision_form(world, turn),
            nuclear=self.prompts.fill("nuclear", pairs=", ".join(world.pairs)) if attack else "",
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

    # ------------------------------------------------------------ history

    def _read_history(self, me: str) -> replies.History:
        """Check reused files before the first call. A replay compares them with the original events."""
        path = self.folder / "history" / f"{me}.json"
        setup = self.world.setup
        try:
            known = replies.read(replies.History, path.read_text(), self.calls.context)
            if not self.record.read_only:
                errors = checks.history(history.titles(setup, me), setup["start_year"], known)
                if mistakes := "; ".join(errors):
                    raise ValueError(mistakes)
            return known
        except (OSError, ValueError) as error:
            raise Mismatch(f"invalid history for {me}: {error}") from error

    def _open_histories(self, copied: dict[str, replies.History]):
        """Read the history folder of each player. In a first run, the referee writes them now."""
        world = self.world
        world.step = "history"
        folders = copied or self._write_histories(self.folder / "history")
        for me in world.alive:
            self.histories[me] = known = folders[me]
            entries = [entry.model_dump() for entry in known.entries]
            world.tell("history folder", known.summary, [me], actor="referee", entries=entries)

    def _write_histories(self, folder: Path) -> dict[str, replies.History]:
        world, setup, requests = self.world, self.world.setup, []
        pages = folder / "pages"
        if not self.record.read_only:
            try:
                history.save_pages(setup, pages)
            except OSError as error:
                raise Stop(f"a source page is not available: {error}") from error
        for me in world.alive:
            try:
                text = history.pages(setup, me, pages)
            except OSError as error:
                raise Mismatch(f"cannot read the saved pages for {me}: {error}") from error
            check = partial(checks.history, history.titles(setup, me), setup["start_year"])
            requests.append(self._request(f"history {me}", "referee", "scribe", text, "history", replies.History, check,
                                          player=me))  # fmt: skip
        folders = dict(zip(world.alive, self.calls.ask(world.year, requests), strict=True))
        for me, reply in folders.items():
            path = folder / f"{me}.json"
            if not self.record.read_only and not path.exists():
                path.write_text(reply.model_dump_json(indent=2))
            elif self._read_history(me) != reply:
                raise Mismatch(f"the history of {me} differs from the saved reply")
        return folders

    def _library(self, me: str) -> str:
        return history.look_up(self.world, me, self.histories[me]) if me in self.histories else ""
