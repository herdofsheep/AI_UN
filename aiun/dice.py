"""Chance. Each draw has its own key, so an action cannot shift the draw of another event."""

import hashlib


class Dice:
    def __init__(self, seed: int, record):
        self.seed, self.record = seed, record

    def number(self, year: int, event: str, who: str) -> tuple[str, float]:
        """The same key gives the same number from 0 to 1 in every run with this seed."""
        key = f"{self.seed}/{year}/{event}/{who}"
        return key, int.from_bytes(hashlib.sha256(key.encode()).digest()[:8]) / 2**64

    def between(self, year: int, event: str, who: str, low: float, high: float) -> float:
        key, draw = self.number(year, event, who)
        value = low + draw * (high - low)
        self.record.draw(year, key, draw, [low, high], value)
        return value

    def pick(self, year: int, event: str, who: str, chances: dict[str, float], otherwise: str) -> str:
        """Draw one outcome. The first in `chances` has the first place. `otherwise` takes the rest."""
        key, draw = self.number(year, event, who)
        outcome, edge = otherwise, 0.0
        for name, chance in chances.items():
            edge += chance
            if draw < edge:
                outcome = name
                break
        self.record.draw(year, key, draw, chances, outcome)
        return outcome

    def happens(self, year: int, event: str, who: str, chance: float) -> bool:
        return self.pick(year, event, who, {"yes": chance}, "no") == "yes"
