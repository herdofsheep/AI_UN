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
from aiun.models import Answer, limits_of
from aiun.record import Mismatch, Record
from aiun.setup import LONDON, model_of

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

    @property
    def role(self) -> str:
        return "referee" if self.actor == "referee" else "player"


class Calls:
    def __init__(self, setup: dict, record: Record, prompts, adapters: dict, clock=time):
        """`adapters` holds one model tool for "player" and one for "referee". It is empty for a replay."""
        self.setup, self.record, self.prompts, self.adapters, self.clock = setup, record, prompts, adapters, clock
        self.context = {"words": setup["words"], "turn": setup["turn"], "players": list(setup["players"])}
        self.usage = [] if record.read_only else record.usage_reports()
        self.count = 0

    def ask(self, year: int, requests: list[Request]) -> list[replies.Form | None]:
        """One valid reply for each request, in the same order. A player with no valid reply gives None."""
        valid, waiting = {}, dict(enumerate(requests))
        most = self.setup["turn"].get("attempts", 2)  # a run from before this setting has 2
        for attempt in count(1):
            answers, new = self._get_replies(year, attempt, waiting)
            self.count += len(answers)
            for place, request in list(waiting.items()):
                reply = answers[place]
                try:
                    valid[place] = self._read(request, reply)
                    del waiting[place]
                except ValueError as mistakes:
                    known = {"prompt": requests[place].prompt, "reply": reply, "mistakes": mistakes}
                    waiting[place] = replace(request, prompt=self.prompts.fill("correction", **known))
            if attempt % most == 0:
                # A year cannot go on without a referee. The run stops, and a resumed run asks as often again.
                waiting = {place: request for place, request in waiting.items() if request.actor == "referee"}
                if waiting and new:
                    raise Stop(f"{most} bad replies of the referee in {year}. Read them in the record, then resume")
            if not waiting:
                return [valid.get(place) for place in range(len(requests))]

    def _read(self, request: Request, reply: str) -> replies.Form:
        form = replies.read(request.form, reply, self.context)
        if mistakes := "; ".join(request.check(form)):
            raise ValueError(mistakes)
        return form

    def _saved(self, year: int, attempt: int, request: Request) -> str | None:
        """The reply to this request in the record. The request must be the same as at that time."""
        saved = self.record.saved_call(year, request.step, request.actor, attempt)
        if saved is None:
            return None
        if saved["model"] != model_of(self.setup, request.actor):
            raise Mismatch(f"the model of {request.actor} in {year}, {request.step}, differs from the run file")
        for part in ("system", "dispatch", "prompt"):
            if saved[part] != getattr(request, part):
                raise Mismatch(f"the {part} of {request.actor} in {year}, {request.step}, is not the one in the record")
        return saved["reply"]

    # ------------------------------------------------------------ new calls

    def _get_replies(self, year: int, attempt: int, requests: dict[int, Request]) -> tuple[dict[int, str], bool]:
        """Read saved replies once. Retry only the calls that still have no result."""
        answers, new, waits = {}, False, list(WAITS)
        while True:
            missing = []
            for place, request in requests.items():
                if place in answers:
                    continue
                reply = self._saved(year, attempt, request)
                if reply is None:
                    missing.append(request)
                else:
                    answers[place] = reply
            if not missing:
                return answers, new
            if not self.adapters:
                raise Stop(f"the record has no reply of {missing[0].actor} for {year}, {missing[0].step}")
            self._wait_for_limits()
            # The first call goes alone, because its reply shows the state of the usage limits.
            ready = [request for request in missing if self._knows_limits(model_of(self.setup, request.actor))]
            failure = self._call(year, attempt, ready or missing[:1])
            new = True
            if failure:
                self.record.notice(f"failure: {failure}")
                if not waits:
                    raise Stop(failure)
                self._sleep_until(self.clock.time() + waits.pop(0))

    def _call(self, year: int, attempt: int, requests: list[Request]) -> str:
        """Ask in parallel and save each reply when it arrives. Give the text of a technical failure, if any."""
        before, failure = json.dumps(self.usage[-1] if self.usage else None), ""
        missing_report = False
        interrupted = None
        with ThreadPoolExecutor(len(requests)) as pool:
            jobs = {pool.submit(self._ask_model, year, attempt, request): request for request in requests}
            for job in as_completed(jobs):
                try:
                    answer, started = job.result()
                except (Exception, KeyboardInterrupt) as error:
                    # Collect the other workers' reports before we stop.
                    interrupted = error
                    continue
                request = jobs[job]
                model = model_of(self.setup, request.actor)
                reports = answer.reports or ([answer.usage] if answer.usage else [])
                for report in reports:
                    self.usage.append(report)
                    self.record.save_usage(report)
                if (limits := limits_of(model)) and not any(self._complete(report, limits) for report in reports):
                    missing_report = True
                if answer.model != model and not answer.failure:
                    answer.failure = f"asked for {model} and got {answer.model}"
                self._save(year, attempt, request, answer, started, before)
                failure = answer.failure or failure
        if interrupted:
            raise interrupted
        if missing_report or (not self.usage and not failure):
            self._wait_for_limits()
            raise Stop(
                "the reply has no report of the usage limits for both windows. Check your usage by hand, then resume"
            )
        return failure

    def _save(self, year: int, attempt: int, request: Request, answer: Answer, started: float, before: str):
        seconds = round(self.clock.time() - started, 1)
        log.info(f"{year} {request.step}, {request.actor}: {answer.failure or f'{seconds} s'}")
        self.record.save_call(
            failure=answer.failure, year=year, step=request.step, actor=request.actor, attempt=attempt,
            model=answer.model or model_of(self.setup, request.actor),
            system=request.system, dispatch=request.dispatch, prompt=request.prompt, reply=answer.reply,
            started=datetime.fromtimestamp(started, UTC).isoformat(timespec="seconds"),
            seconds=seconds, tokens_in=answer.tokens_in, tokens_cached=answer.tokens_cached,
            tokens_out=answer.tokens_out, usage_before=before, usage_after=json.dumps(answer.usage), raw=answer.raw,
        )  # fmt: skip

    def _ask_model(self, year: int, attempt: int, request: Request) -> tuple[Answer, float]:
        name = f"{year} {request.step} {request.actor}{' again' if attempt > 1 else ''}"
        model, started = model_of(self.setup, request.actor), self.clock.time()
        return self.adapters[request.role](name, model, request.system, request.dispatch, request.prompt), started

    # ------------------------------------------------------------ usage limits

    def _knows_limits(self, model: str) -> bool:
        """True if a reply showed the limits of this model, and they did not reset since then."""
        return any(self._complete(report, limits_of(model)) for report in self.usage)

    def _complete(self, report: dict, limits: Iterable[str]) -> bool:
        windows = report.get("unifiedWindows") or {}
        return all(
            isinstance(window := windows.get(name), dict)
            and isinstance(window.get("utilization"), int | float)
            and math.isfinite(window["utilization"])
            and window["utilization"] >= 0
            and isinstance(window.get("resetsAt"), int | float)
            and window["resetsAt"] > self.clock.time()
            for name in limits
        )

    def _wait_for_limits(self):
        """Wait for the reset when a limit is near. Stop after a report of paid use.

        Each alert counts until its own reset. Calls run in parallel, so the last report can be an old one.
        """
        now, alerts = self.clock.time(), []
        for usage in self.usage:
            if usage.get("isUsingOverage") and (usage.get("resetsAt") or math.inf) > now:
                raise Stop("a call used paid extra use. Resume after the limit resets")
            for name, limit in self.setup["limits"].items():
                window = (usage.get("unifiedWindows") or {}).get(name) or {}
                reset, used = window.get("resetsAt"), window.get("utilization")
                if isinstance(used, int | float) and used >= limit:
                    if not isinstance(reset, int | float):
                        raise Stop(f"the {name} limit has no reset time")
                    if reset > now:
                        alerts.append((reset, used, name))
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
