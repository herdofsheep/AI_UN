"""The record of one run: one SQLite file that only grows.

Each thing that happens is an event with a list of readers. The world, the registers and
every view come from these rows alone.

The same code runs, resumes and replays a run. It starts at the first year each time. If a
row already exists, the record compares it with the new row and writes nothing.
"""

import json
import logging
import sqlite3
from collections import Counter
from dataclasses import dataclass
from datetime import UTC, datetime
from pathlib import Path

log = logging.getLogger("aiun")
CALL_COLUMNS = (
    "year INTEGER, step TEXT, actor TEXT, attempt INTEGER, model TEXT, system TEXT, dispatch TEXT, "
    "prompt TEXT, reply TEXT, started TEXT, seconds REAL, tokens_in INTEGER, tokens_cached INTEGER, "
    "tokens_out INTEGER, usage_before TEXT, usage_after TEXT, raw TEXT"
)
TABLES = {
    "events": "public INTEGER UNIQUE, year INTEGER, step TEXT, kind TEXT, actor TEXT, readers TEXT, text TEXT, "
    "data TEXT, because TEXT",
    "changes": "year INTEGER, path TEXT, old TEXT, new TEXT, unit TEXT, reason TEXT, because TEXT",
    "draws": "year INTEGER, key TEXT UNIQUE, draw REAL, chances TEXT, outcome TEXT",
    "calls": f"{CALL_COLUMNS}, UNIQUE (year, step, actor, attempt)",
    "failures": f"{CALL_COLUMNS}, failure TEXT",
    "usage": "time TEXT, report TEXT",
    "notices": "time TEXT, text TEXT",
}


class Mismatch(Exception):
    """The code or the inputs no longer give what the record holds."""


@dataclass(frozen=True)
class Event:
    id: int
    public: int | None  # the number that players can cite. Private events have none
    year: int
    step: str
    kind: str
    actor: str
    readers: tuple[str, ...]
    text: str
    data: dict
    because: tuple[int, ...]  # earlier events

    @classmethod
    def from_row(cls, row) -> "Event":
        lists = {"readers": tuple(json.loads(row["readers"])), "because": tuple(json.loads(row["because"]))}
        return cls(**{**dict(row), **lists, "data": json.loads(row["data"])})

    def __str__(self) -> str:
        return f"#{self.public} ({self.year}) {self.text}" if self.public else f"({self.year}) {self.text}"


class Record:
    def __init__(self, path: Path | str, everyone: tuple[str, ...] = (), read_only: bool = False):
        """Open or make a record. `everyone` lists the readers of a public event."""
        self.read_only = read_only
        self.everyone = everyone
        self.events: list[Event] = []
        self.public: dict[int, Event] = {}
        self._rows = Counter()
        self._db = sqlite3.connect(f"{Path(path).resolve().as_uri()}?mode=ro" if read_only else path, uri=read_only)
        self._db.row_factory = sqlite3.Row
        if not read_only and self._has_table("events") and self.finished:
            # A resume of a finished run must not even add a new table or index.
            self._db.execute("PRAGMA query_only = ON")
            self.read_only = True
        if not self.read_only:
            self._make_tables()

    def _has_table(self, table: str) -> bool:
        row = self._db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = ?", (table,))
        return row.fetchone() is not None

    def _make_tables(self):
        for table, columns in TABLES.items():
            self._db.executescript(f"""
                CREATE TABLE IF NOT EXISTS {table} (id INTEGER PRIMARY KEY, {columns});
                CREATE TRIGGER IF NOT EXISTS {table}_no_update BEFORE UPDATE ON {table}
                    BEGIN SELECT RAISE(ABORT, 'the record only grows'); END;
                CREATE TRIGGER IF NOT EXISTS {table}_no_delete BEFORE DELETE ON {table}
                    BEGIN SELECT RAISE(ABORT, 'the record only grows'); END;
                CREATE TRIGGER IF NOT EXISTS {table}_closed BEFORE INSERT ON {table}
                    WHEN EXISTS (SELECT 1 FROM events WHERE kind = 'end')
                    BEGIN SELECT RAISE(ABORT, 'this run is finished'); END;
            """)
        self._db.execute("CREATE INDEX IF NOT EXISTS run_end ON events(kind) WHERE kind = 'end'")

    # ------------------------------------------------------------ write

    def _write(self, table: str, **row) -> int:
        self._rows[table] += 1
        row = {"id": self._rows[table], **row}
        saved = self._db.execute(f"SELECT * FROM {table} WHERE id = ?", (row["id"],)).fetchone()
        if saved is None:
            if self.read_only:
                raise Mismatch(f"the record has no {table} row {row['id']}")
            places = ", ".join("?" * len(row))
            self._db.execute(f"INSERT INTO {table} ({', '.join(row)}) VALUES ({places})", tuple(row.values()))
        elif dict(saved) != row:
            raise Mismatch(f"{table} row {row['id']} differs.\nRecord: {dict(saved)}\nNow: {row}")
        return row["id"]

    def add(self, year, step, kind, actor, text, readers=None, data=None, because=()) -> Event:
        """Add an event. With no `readers` it is public and gets the next public number."""
        event = Event(
            id=self._rows["events"] + 1,
            public=len(self.public) + 1 if readers is None else None,
            year=year,
            step=step,
            kind=kind,
            actor=actor,
            readers=tuple(self.everyone if readers is None else readers),
            text=text,
            data=data or {},
            because=tuple(because),
        )
        row = {name: getattr(event, name) for name in Event.__dataclass_fields__ if name != "id"}
        row |= {name: _json(row[name]) for name in ("readers", "data", "because")}
        self._write("events", **row)
        self.events.append(event)
        if event.public:
            self.public[event.public] = event
        return event

    def change(self, year, path, old, new, unit, reason, because=()):
        self._write("changes", year=year, path=path, old=_json(old), new=_json(new), unit=unit, reason=reason,
                    because=_json(because))  # fmt: skip

    def draw(self, year, key, draw, chances, outcome):
        self._write("draws", year=year, key=key, draw=draw, chances=_json(chances), outcome=str(outcome))

    def save_call(self, failure: str = "", **call):
        """Keep failed attempts for measurement. Only a reply in calls can stand in for a new call."""
        table = "failures" if failure else "calls"
        if failure:
            call["failure"] = failure
        names = ", ".join(call)
        places = ", ".join("?" * len(call))
        self._db.execute(f"INSERT INTO {table} ({names}) VALUES ({places})", tuple(call.values()))
        self.commit()

    def save_usage(self, report: dict):
        """Save a report on the usage limits. A failed call can report paid use, and it has no row in `calls`."""
        self._db.execute(
            "INSERT INTO usage (time, report) VALUES (?, ?)", (datetime.now(UTC).isoformat(), _json(report))
        )
        self.commit()

    def notice(self, text: str):
        """Note a start, a pause or an error of the runner. A replay ignores these rows."""
        log.info(text)
        if not self.read_only and not self.finished:
            self._db.execute("INSERT INTO notices (time, text) VALUES (?, ?)", (datetime.now(UTC).isoformat(), text))
            self.commit()

    def commit(self):
        self._db.commit()

    def check_length(self, calls: int):
        """A matching prefix is not enough if this version skips the last rows."""
        for table in ("events", "changes", "draws", "calls"):
            expected = calls if table == "calls" else self._rows[table]
            actual = self._db.execute(f"SELECT count(*) FROM {table}").fetchone()[0]
            if actual != expected:
                raise Mismatch(f"the table {table} has {actual} rows, the replay used {expected}")

    # ------------------------------------------------------------ read

    def view(self, reader: str, since: int = 0, kinds: set[str] | None = None) -> list[Event]:
        """The events that this reader can see. Every prompt takes its text from here."""
        return [e for e in self.events if reader in e.readers and e.year >= since and (not kinds or e.kind in kinds)]

    def saved_call(self, year, step, actor, attempt) -> dict | None:
        row = self._db.execute(
            "SELECT * FROM calls WHERE (year, step, actor, attempt) = (?, ?, ?, ?)", (year, step, actor, attempt)
        ).fetchone()
        return dict(row) if row else None

    def usage_reports(self) -> list[dict]:
        return [json.loads(row["report"]) for row in self.rows("usage")]

    def rows(self, table: str) -> list[dict]:
        if table not in TABLES:
            raise ValueError(f"unknown table {table!r}")
        # Earlier run folders predate the separate records of usage and failed calls.
        if table in ("usage", "failures") and not self._has_table(table):
            return []
        return [dict(row) for row in self._db.execute(f"SELECT * FROM {table} ORDER BY id")]

    def saved_events(self) -> list[Event]:
        return [Event.from_row(row) for row in self._db.execute("SELECT * FROM events ORDER BY id")]

    @property
    def finished(self) -> bool:
        return self._db.execute("SELECT 1 FROM events WHERE kind = 'end'").fetchone() is not None


def _json(value) -> str:
    return json.dumps(value, ensure_ascii=False)
