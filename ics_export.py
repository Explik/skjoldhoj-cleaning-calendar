"""Turn duties into an iCalendar (.ics) file.

Each room or apartment group gets one recurring event per year, so that the
user can edit or delete all of its duties together. The rotation starts over
every year, so a series cannot continue into the next one.
"""

from datetime import datetime, timedelta, timezone

from icalendar import Calendar, Event

from i18n import duty_label, text
from schedule import STAIRCASES, Duty


def _uid(duty: Duty) -> str:
    # Independent of language, period and room filter, so that importing again
    # can update a series instead of duplicating it.
    rooms = "-".join(map(str, duty.rooms))
    week = f"-w{duty.week:02}" if _is_extra(duty) else ""
    return (
        f"{duty.staircase}-{duty.year}-{rooms}{week}@skjoldhoj-cleaning-calendar"
    ).lower()


def _is_extra(duty: Duty) -> bool:
    """Whether the duty breaks the rotation and so cannot be in a series."""
    return duty.week in STAIRCASES[duty.staircase].exceptions


def _event(duty: Duty, lang: str, now: datetime) -> Event:
    event = Event()
    event.add("uid", _uid(duty))
    event.add("dtstamp", now)
    event.add("dtstart", duty.monday)
    event.add("dtend", duty.monday + timedelta(days=1))  # Exclusive.
    label = duty_label(lang, duty.staircase, duty)
    event.add("summary", f"{text(lang, 'event')}: {label}")
    # No week number, as the text is shared by the whole series.
    event.add("description", text(lang, "staircase_name", name=duty.staircase))
    event.add("transp", "TRANSPARENT")  # Do not mark the person as busy.
    return event


def build_ics(duties: list[Duty], lang: str) -> bytes:
    calendar = Calendar()
    calendar.add("prodid", "-//Skjoldhoj cleaning calendar//EN")
    calendar.add("version", "2.0")
    now = datetime.now(timezone.utc)

    series: dict[str, list[Duty]] = {}
    for duty in duties:
        series.setdefault(_uid(duty), []).append(duty)

    for first, *later in series.values():
        event = _event(first, lang, now)
        if later:
            interval = STAIRCASES[first.staircase].weeks_between_duties
            event.add(
                "rrule",
                {"freq": "weekly", "interval": interval, "count": 1 + len(later)},
            )
        calendar.add_component(event)
        # The task alternates, so some occurrences need a title of their own.
        for duty in later:
            if duty.task != first.task:
                changed = _event(duty, lang, now)
                changed.add("recurrence-id", duty.monday)
                calendar.add_component(changed)
    return calendar.to_ical()
