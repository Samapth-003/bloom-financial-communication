from pydantic import Field

from .runtime import BaseRecord, Key, Short


class Record(BaseRecord):
    author: Short
    text: str = Field(min_length=1, max_length=1800)
    reply_to: Key | None = None


def analyze(rows):
    """One shared team room per company. The gateway asserts authorship."""
    rooms = {}
    for r in rows:
        room = rooms.setdefault(
            r.entity, dict(count=0, last=r.at.isoformat(), participants=[])
        )
        room["count"] += 1
        if r.author not in room["participants"]:
            room["participants"].append(r.author)
    return rooms
