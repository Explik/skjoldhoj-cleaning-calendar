import csv
from datetime import date
from pathlib import Path

import pytest

from schedule import (
    COMMON,
    KITCHEN,
    SHARED,
    duties_for_week,
    duties_in_period,
    week_53_mondays,
)

FIXTURES = Path(__file__).parent / "fixtures"


def read(name):
    with open(FIXTURES / name, newline="") as file:
        return list(csv.DictReader(file))


@pytest.mark.parametrize("staircase", ["A", "D"])
def test_a_and_d_match_pdf(staircase):
    expected = {
        (int(r["week"]), int(r["room"]), r["task"])
        for r in read(f"{staircase.lower()}.csv")
    }
    actual = {
        (week, item.rooms[0], item.task)
        for week in range(1, 54)
        for item in duties_for_week(staircase, week)
    }
    assert len(expected) == 104
    assert actual == expected


def test_b_matches_pdf():
    expected = {int(r["week"]): r["group"] for r in read("b.csv")}
    actual = {
        week: "+".join(map(str, item.rooms))
        for week in range(1, 54)
        for item in duties_for_week("B", week)
    }
    assert len(expected) == 26
    assert actual == expected
    assert actual[51] == "4+5"


def test_year_boundary_skips_week_53():
    # Monday 28 December 2026 is week 53; 4 January 2027 is week 1.
    duties = duties_in_period("A", date(2026, 12, 21), date(2027, 1, 4))
    assert [(d.year, d.week, d.monday, d.rooms, d.task) for d in duties] == [
        (2026, 52, date(2026, 12, 21), (5,), KITCHEN),
        (2026, 52, date(2026, 12, 21), (6,), COMMON),
        (2027, 1, date(2027, 1, 4), (11,), COMMON),
        (2027, 1, date(2027, 1, 4), (12,), KITCHEN),
    ]
    assert week_53_mondays(date(2026, 12, 21), date(2027, 1, 4)) == [date(2026, 12, 28)]


def test_week_1_can_start_in_december():
    duty = duties_in_period("B", date(2024, 12, 30), date(2024, 12, 30))[0]
    assert (duty.year, duty.week, duty.rooms, duty.task) == (2025, 1, (1, 2), SHARED)


def test_period_without_a_monday_is_empty():
    assert duties_in_period("A", date(2026, 3, 3), date(2026, 3, 8)) == []


def test_single_room_is_a_subset_of_all():
    period = date(2026, 1, 1), date(2026, 12, 31)
    everyone = duties_in_period("D", *period)
    assert duties_in_period("D", *period, room=3) == [d for d in everyone if d.rooms == (3,)]


def test_b_apartment_gets_its_groups_duties():
    duties = duties_in_period("B", date(2026, 1, 1), date(2026, 12, 31), room=5)
    assert [d.week for d in duties] == [5, 15, 25, 35, 45, 51]
    assert {d.rooms for d in duties} == {(4, 5)}
