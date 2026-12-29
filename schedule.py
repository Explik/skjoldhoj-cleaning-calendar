"""The cleaning rotation shared by staircases A, B and D.

Every schedule is an ordered list of groups taking turns, one per cleaning
week. The staircases differ only in their groups, in which weeks are cleaning
weeks, and in whether the two rooms of a group have separate tasks.
"""

from collections.abc import Iterator
from dataclasses import dataclass, field
from datetime import date, timedelta

KITCHEN = "kitchen"
COMMON = "common"
SHARED = "shared"  # The whole group does the duty together (staircase B).

Group = tuple[int, ...]


@dataclass(frozen=True)
class Staircase:
    name: str
    groups: tuple[Group, ...]
    weeks: range
    offset: int  # Added to the turn number of the first week in `weeks`.
    split_tasks: bool
    exceptions: dict[int, Group] = field(default_factory=dict)

    @property
    def rooms(self) -> list[int]:
        return [room for group in self.groups for room in group]


@dataclass(frozen=True)
class Assignment:
    rooms: Group
    task: str


@dataclass(frozen=True)
class Duty:
    staircase: str
    year: int  # ISO year, which can differ from monday.year in week 1.
    week: int
    monday: date
    rooms: Group
    task: str


def _pairs(first: int) -> tuple[Group, ...]:
    return tuple((room, room + 1) for room in range(first, first + 12, 2))


STAIRCASES = {
    "A": Staircase("A", _pairs(1), range(1, 53), offset=-1, split_tasks=True),
    "B": Staircase(
        "B",
        ((1, 2), (3,), (4, 5), (6,), (7, 8)),
        range(1, 52, 2),
        offset=0,
        split_tasks=False,
        # The PDF breaks its own rotation here, which would give 1+2.
        exceptions={51: (4, 5)},
    ),
    "D": Staircase("D", _pairs(3), range(1, 53), offset=-1, split_tasks=True),
}


def duties_for_week(staircase: str, week: int) -> list[Assignment]:
    """Who cleans what in an ISO week. Empty if the schedule has no duty."""
    plan = STAIRCASES[staircase]
    if week not in plan.weeks:
        return []
    turn = plan.weeks.index(week) + plan.offset
    cycle, position = divmod(turn, len(plan.groups))
    group = plan.exceptions.get(week, plan.groups[position])
    if not plan.split_tasks:
        return [Assignment(group, SHARED)]
    # The two rooms swap tasks every time the rotation starts over.
    tasks = (KITCHEN, COMMON) if cycle % 2 == 0 else (COMMON, KITCHEN)
    return [Assignment((room,), task) for room, task in zip(group, tasks)]


def mondays_in_period(start: date, end: date) -> Iterator[date]:
    """Every Monday from start to end, both included."""
    monday = start + timedelta(days=-start.weekday() % 7)
    while monday <= end:
        yield monday
        monday += timedelta(weeks=1)


def duties_in_period(
    staircase: str, start: date, end: date, room: int | None = None
) -> list[Duty]:
    """Duties whose Monday is in the period, for one room or for all."""
    duties = []
    for monday in mondays_in_period(start, end):
        year, week, _ = monday.isocalendar()
        for item in duties_for_week(staircase, week):
            if room is None or room in item.rooms:
                duties.append(
                    Duty(staircase, year, week, monday, item.rooms, item.task)
                )
    return duties


def week_53_mondays(start: date, end: date) -> list[date]:
    """Mondays of any week 53 in the period, which no schedule covers."""
    return [m for m in mondays_in_period(start, end) if m.isocalendar().week == 53]
