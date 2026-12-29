"""Turn duties into an iCalendar (.ics) file."""

from datetime import datetime, timedelta, timezone

from icalendar import Calendar, Event

from i18n import duty_label, text
from schedule import Duty


def _uid(duty: Duty) -> str:
    # Independent of language and room filter, so that importing again can
    # update an event instead of duplicating it.
    rooms = "-".join(map(str, duty.rooms))
    return (
        f"{duty.staircase}-{duty.year}-w{duty.week:02}-{rooms}"
        "@skjoldhoj-cleaning-calendar"
    ).lower()


def build_ics(duties: list[Duty], lang: str) -> bytes:
    calendar = Calendar()
    calendar.add("prodid", "-//Skjoldhoj cleaning calendar//EN")
    calendar.add("version", "2.0")
    now = datetime.now(timezone.utc)
    for duty in duties:
        staircase = text(lang, "staircase_name", name=duty.staircase)
        label = duty_label(lang, duty.staircase, duty)
        event = Event()
        event.add("uid", _uid(duty))
        event.add("dtstamp", now)
        event.add("dtstart", duty.monday)
        event.add("dtend", duty.monday + timedelta(days=1))  # Exclusive.
        event.add("summary", f"{text(lang, 'event')}: {label}")
        event.add("description", f"{staircase}, {text(lang, 'week').lower()} {duty.week}")
        event.add("transp", "TRANSPARENT")  # Do not mark the person as busy.
        calendar.add_component(event)
    return calendar.to_ical()
