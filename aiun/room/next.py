"""Wait until requests are ready and print their ids as a JSON list. ["END"]: the work is over. []: nothing yet."""

import json
import pathlib
import time

ROOMS = pathlib.Path(__file__).parent / "rooms"
AGAIN = 600  # seconds after which somebody else gets a request with no reply


def ready() -> list[str]:
    now, names = time.time(), []
    for request in sorted(ROOMS.glob("*/request.md")):
        room = request.parent
        taken = room / "taken"
        if not (room / "reply.json").exists() and not (taken.exists() and now - taken.stat().st_mtime < AGAIN):
            names.append(room.name)
    return names


def wait(seconds: int = 280) -> list[str]:
    end = time.time() + seconds
    while time.time() < end:
        if ready():
            time.sleep(1)  # the requests of one step arrive together
            names = ready()
            for name in names:
                (ROOMS / name / "taken").touch()
            return names
        if (ROOMS / "END").exists():
            return ["END"]
        time.sleep(0.5)
    return []


print(json.dumps(wait()))
