from datetime import date, datetime, timedelta

import pytest
from dateutil.rrule import rrulestr
from icalendar import Calendar

from ics_export import build_ics
from i18n import duty_label
from schedule import duties_in_period

YEAR = date(2026, 1, 1), date(2026, 12, 31)


def events(duties, lang="da"):
    return Calendar.from_ical(build_ics(duties, lang)).walk("VEVENT")


def occurrences(duties):
    """Every (date, title) a calendar app shows, sorted."""
    found = {}
    parsed = events(duties)
    for event in parsed:
        if "recurrence-id" in event:
            continue
        start = event.decoded("dtstart")
        days = [start]
        if "rrule" in event:
            rule = event["rrule"].to_ical().decode()
            midnight = datetime.combine(start, datetime.min.time())
            days = [day.date() for day in rrulestr(rule, dtstart=midnight)]
        for day in days:
            key = str(event["uid"]), day
            assert key not in found
            found[key] = str(event["summary"])
    for event in parsed:
        if "recurrence-id" in event:
            key = str(event["uid"]), event.decoded("recurrence-id")
            assert key in found  # Must replace an occurrence of the series.
            assert event.decoded("dtstart") == key[1]
            found[key] = str(event["summary"])
    return sorted((day, title) for (_, day), title in found.items())


@pytest.mark.parametrize("staircase", ["A", "B", "D"])
@pytest.mark.parametrize(
    "period",
    [
        YEAR,
        (date(2026, 6, 29), date(2026, 12, 28)),
        (date(2026, 10, 1), date(2028, 3, 1)),  # Crosses New Year twice.
        (date(2026, 12, 14), date(2026, 12, 14)),  # Only B's odd week 51.
    ],
)
def test_series_expand_to_exactly_the_duties(staircase, period):
    duties = duties_in_period(staircase, *period)
    assert occurrences(duties) == sorted(
        (duty.monday, f"Rengøring: {duty_label('da', staircase, duty)}")
        for duty in duties
    )


def test_one_series_per_room_and_year():
    found = events(duties_in_period("A", *YEAR, room=3))
    assert len({str(e["uid"]) for e in found}) == 1
    assert [e["rrule"]["interval"] for e in found if "rrule" in e] == [[6]]


def test_b_week_51_is_a_separate_event():
    found = events(duties_in_period("B", *YEAR, room=4))
    assert [str(e["uid"]).split("@")[0] for e in found] == ["b-2026-4-5", "b-2026-4-5-w51"]
    assert "rrule" not in found[1]


def test_event_dates_and_transparency():
    for event in events(duties_in_period("D", *YEAR)):
        start = event.decoded("dtstart")
        assert type(start) is date
        assert start.weekday() == 0
        assert event.decoded("dtend") - start == timedelta(days=1)
        assert event["transp"] == "TRANSPARENT"


def test_uids_ignore_language_and_filter():
    everyone = duties_in_period("A", *YEAR)
    danish = [str(e["uid"]) for e in events(everyone, "da")]
    english = [str(e["uid"]) for e in events(everyone, "en")]
    one_room = [str(e["uid"]) for e in events(duties_in_period("A", *YEAR, room=3))]
    assert danish == english
    assert one_room and set(one_room) < set(danish)


def test_texts_in_both_languages():
    duties = duties_in_period("A", date(2026, 1, 5), date(2026, 1, 5))
    assert [str(e["summary"]) for e in events(duties, "da")] == [
        "Rengøring: Værelse 1: Køkken",
        "Rengøring: Værelse 2: Fællesrum m.m.",
    ]
    assert str(events(duties, "en")[0]["summary"]) == "Cleaning: Room 1: Kitchen"
    assert str(events(duties, "da")[0]["description"]) == "A-opgang"
