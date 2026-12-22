"""Ask the models: save each reply, check it, ask once for a correction, and watch the usage limits.

A reply that is in the record takes the place of a new call. So a resumed run asks only for
what is missing, and a replay asks for nothing.
"""

import json
import logging
import math
import time
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor, as_completed
from dataclasses import dataclass, replace
from datetime import UTC, datetime
from itertools import count

from aiun import replies
from aiun.models import Answer
from aiun.record import Mismatch, Record
from aiun.setup import LONDON

log = logging.getLogger("aiun")
HOUR = 3600
WAITS = (60, 600)  # seconds before a new try after a technical failure


class Stop(Exception):
    """The run cannot go on now. `aiun resume` continues at the first missing reply."""


@dataclass(frozen=True)
class Request:
    step: str  # for example "messages 1" or "history Europe"
    actor: str  # a player or "referee"
    system: str
    dispatch: str  # what the actor reads first. Later calls of the same year reuse it
    prompt: str
    form: type[replies.Form]
    check: Callable[[replies.Form], Iterable[str]]


class Calls:
    def __init__(self, setup: dict, record: Record, prompts, adapters: dict, clock=time):
        """`adapters` holds one model tool for "player" and one for "referee". It is empty for a replay."""
        self.setup, self.record, self.prompts, self.adapters, self.clock = setup, record, prompts, adapters, clock
        self.context = {"words": setup["words"], "turn": setup["turn"], "players": list(setup["players"])}
        self.usage = record.usage_reports()  # all of them, because a later report must not hide an alert

    def ask(self, year: int, requests: list[Request]) -> list[replies.Form | None]:
        """One valid reply for each request, in the same order. A player with two bad replies gives None."""
        valid, waiting = {}, dict(enumerate(requests))
        for attempt in count(1):
            new = self._call_missing(year, attempt, list(waiting.values()))
            for place, request in list(waiting.items()):
                reply = self._saved(year, attempt, request)["reply"]
                try:
                    valid[place] = self._read(request, reply)
                    del waiting[place]
                except ValueError as mistakes:
                    known = {"prompt": requests[place].prompt, "reply": reply, "mistakes": mistakes}
                    waiting[place] = replace(request, prompt=self.prompts.fill("correction", **known))
            if attempt % 2 == 0:
                # A year cannot go on without a referee. The run stops, and a resumed run asks twice again.
                waiting = {place: request for place, request in waiting.items() if request.actor == "referee"}
                if waiting and new:
                    raise Stop(f"two bad replies of the referee in {year}. Read them in the record, then resume")
            if not waiting:
                return [valid.get(place) for place in range(len(requests))]

    def _read(self, request: Request, reply: str) -> replies.Form:
        form = replies.read(request.form, reply, self.context)
        if mistakes := "; ".join(request.check(form)):
            raise ValueError(mistakes)
        return form

    def _saved(self, year: int, attempt: int, request: Request) -> dict | None:
        """The reply to this request in the record. The request must be the same as at that time."""
        saved = self.record.saved_call(year, request.step, request.actor, attempt)
        for part in ("system", "dispatch", "prompt") if saved else ():
            if saved[part] != getattr(request, part):
                raise Mismatch(f"the {part} of {request.actor} in {year}, {request.step}, is not the one in the record")
        return saved

    # ------------------------------------------------------------ new calls

    def _call_missing(self, year: int, attempt: int, requests: list[Request]) -> bool:
        """Ask for the replies that the record does not have. Say if there were any."""
        new, waits = False, list(WAITS)
        while missing := [request for request in requests if not self._saved(year, attempt, request)]:
            if not self.adapters:
                raise Stop(f"the record has no reply of {missing[0].actor} for {year}, {missing[0].step}")
            self._wait_for_limits()
            # The first call goes alone, because its reply shows the state of the usage limits.
            failure = self._call(year, attempt, missing if self.usage else missing[:1])
            new = True
            if failure:
                self.record.notice(f"failure: {failure}")
                if not waits:
                    raise Stop(failure)
                self._sleep_until(self.clock.time() + waits.pop(0))
            elif not self.usage:
                raise Stop("the reply has no report of the usage limits. Check your usage by hand, then resume")
        return new

    def _call(self, year: int, attempt: int, requests: list[Request]) -> str:
        """Ask in parallel and save each reply when it arrives. Give the text of a technical failure, if any."""
        before, failure = json.dumps(self.usage[-1] if self.usage else None), ""
        with ThreadPoolExecutor(len(requests)) as pool:
            jobs = {pool.submit(self._ask_model, year, attempt, request): request for request in requests}
            for job in as_completed(jobs):
                request, (answer, model, started) = jobs[job], job.result()
                seconds = round(self.clock.time() - started, 1)
                log.info(f"{year} {request.step}, {request.actor}: {answer.failure or f'{seconds} s'}")
                if answer.usage:
                    self.usage.append(answer.usage)
                    self.record.save_usage(answer.usage)
                if answer.failure or answer.model != model:
                    failure = answer.failure or f"asked for {model} and got {answer.model}"
                    continue
                self.record.save_call(
                    year=year, step=request.step, actor=request.actor, attempt=attempt, model=answer.model,
                    system=request.system, dispatch=request.dispatch, prompt=request.prompt, reply=answer.reply,
                    started=datetime.fromtimestamp(started, UTC).isoformat(timespec="seconds"),
                    seconds=seconds, tokens_in=answer.tokens_in, tokens_cached=answer.tokens_cached,
                    tokens_out=answer.tokens_out, usage_before=before, usage_after=json.dumps(answer.usage),
                    raw=answer.raw,
                )  # fmt: skip
        return failure

    def _ask_model(self, year: int, attempt: int, request: Request) -> tuple[Answer, str, float]:
        role = "referee" if request.actor == "referee" else "player"
        name = f"{year} {request.step} {request.actor}{' again' if attempt > 1 else ''}"
        model, started = self.setup["models"][role], self.clock.time()
        return self.adapters[role](name, model, request.system, request.dispatch, request.prompt), model, started

    # ------------------------------------------------------------ usage limits

    def _wait_for_limits(self):
        """Wait for the reset when a limit is near. Stop after a report of paid use.

        Each alert counts until its own reset. Calls run in parallel, so the last report can be an old one.
        """
        now, alerts = self.clock.time(), []
        for usage in self.usage:
            if usage.get("isUsingOverage") and usage.get("resetsAt", now + 1) > now:
                raise Stop("a call used paid extra use. Resume after the limit resets")
            for name, window in usage.get("unifiedWindows", {}).items():
                if window["resetsAt"] > now and window["utilization"] >= self.setup["limits"].get(name, math.inf):
                    alerts.append((window["resetsAt"], window["utilization"], name))
        if not alerts:
            return
        end, used, name = max(alerts)  # the last reset covers the others
        share = f"{used:.0%} of the {name.replace('_', '-')} limit is used"
        reset = f"{datetime.fromtimestamp(end, LONDON):%d %B %H:%M %Z}"
        if end - now > 6 * HOUR:
            raise Stop(f"{share}. Resume after {reset}")
        self.record.notice(f"pause: {share}. Wait until {reset}")
        self._sleep_until(end + 60)
        self.record.notice("the pause is over")
        self.usage = []  # the next call goes alone and shows the new state

    def _sleep_until(self, end: float):
        """Sleep in short parts, because a computer that sleeps stops the count."""
        while self.clock.time() < end:
            self.clock.sleep(min(60, end - self.clock.time()))
