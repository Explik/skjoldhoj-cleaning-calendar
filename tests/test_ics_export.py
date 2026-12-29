from datetime import date, timedelta

from icalendar import Calendar

from ics_export import build_ics
from schedule import duties_in_period

YEAR = date(2026, 1, 1), date(2026, 12, 31)


def events(duties, lang="da"):
    return Calendar.from_ical(build_ics(duties, lang)).walk("VEVENT")


def test_one_event_per_duty():
    # Week 1 starts in December 2025 and week 53 has no duty: weeks 2-52 remain.
    assert len(events(duties_in_period("A", *YEAR))) == 51 * 2


def test_event_dates_and_transparency():
    for event in events(duties_in_period("D", *YEAR)):
        start = event.decoded("dtstart")
        assert type(start) is date
        assert start.weekday() == 0
        assert event.decoded("dtend") - start == timedelta(days=1)
        assert event["transp"] == "TRANSPARENT"


def test_uids_are_unique_and_ignore_language_and_filter():
    everyone = duties_in_period("A", *YEAR)
    danish = [str(e["uid"]) for e in events(everyone, "da")]
    english = [str(e["uid"]) for e in events(everyone, "en")]
    one_room = [str(e["uid"]) for e in events(duties_in_period("A", *YEAR, room=3))]
    assert danish == english
    assert len(set(danish)) == len(danish)
    assert one_room and set(one_room) < set(danish)


def test_texts_in_both_languages():
    duties = duties_in_period("A", date(2026, 1, 5), date(2026, 1, 5))
    assert [str(e["summary"]) for e in events(duties, "da")] == [
        "Rengøring: Værelse 1: Køkken",
        "Rengøring: Værelse 2: Fællesrum m.m.",
    ]
    assert str(events(duties, "en")[0]["summary"]) == "Cleaning: Room 1: Kitchen"
    assert str(events(duties, "da")[0]["description"]) == "A-opgang, uge 2"
