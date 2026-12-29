from datetime import date
from pathlib import Path

import pytest
from streamlit.testing.v1 import AppTest

from i18n import TEXTS

APP = str(Path(__file__).parent.parent / "app.py")


def run(lang="da", staircase="A"):
    app = AppTest.from_file(APP, default_timeout=30).run()
    app.radio(key="lang").set_value(lang)
    app.radio(key="staircase").set_value(staircase)
    app.run()
    assert not app.exception
    return app


def test_languages_have_the_same_texts():
    assert TEXTS["da"].keys() == TEXTS["en"].keys()


@pytest.mark.parametrize("lang", ["da", "en"])
@pytest.mark.parametrize("staircase, shape", [("A", (52, 13)), ("B", (26, 6)), ("D", (52, 13))])
def test_schedule_has_the_pdf_layout(lang, staircase, shape):
    app = run(lang, staircase)
    table = app.dataframe[0].value  # The schedule comes first.
    assert table.shape == shape
    assert table.iloc[0, 0] == ("Uge 1" if lang == "da" else "Week 1")
    if staircase == "D":
        name = "Værelse" if lang == "da" else "Room"
        assert list(table.columns[1:]) == [f"{name} {n}" for n in range(3, 15)]


@pytest.mark.parametrize(
    "staircase, room, column, weeks",
    [
        ("D", 3, "Room 3", [2, 8, 14, 20, 26, 32, 38, 44, 50]),
        ("B", 5, "Apartment 4+5", [5, 15, 25, 35, 45, 51]),
    ],
)
def test_room_filters_schedule_and_calendar(staircase, room, column, weeks):
    app = run("en", staircase)
    app.selectbox(key=f"room_{staircase}").set_value(room)
    set_period(app, date(2027, 1, 1), date(2027, 12, 31))
    schedule, preview = (element.value for element in app.dataframe)
    assert list(schedule.columns) == ["Week", column]
    assert list(schedule["Week"]) == [f"Week {week}" for week in weeks]
    assert all(schedule[column])
    assert list(preview["Week"]) == weeks


def set_period(app, start, end):
    app.date_input(key="start").set_value(start)
    app.date_input(key="end").set_value(end)
    app.run()
    assert not app.exception


def test_calendar_preview_for_one_room():
    app = run("en", "A")
    app.selectbox(key="room_A").set_value(1)
    set_period(app, date(2027, 1, 1), date(2027, 3, 1))
    preview = app.dataframe[1].value
    assert list(preview["Date"]) == ["11/01/2027", "22/02/2027"]
    assert list(preview["Task"]) == ["Kitchen", "Common room etc."]
    assert app.expander[1].label == "Show events (2)"
    assert len(app.get("download_button")) == 1


def test_week_53_has_no_warning_and_no_download():
    app = run("en", "A")
    set_period(app, date(2026, 12, 28), date(2026, 12, 28))
    assert len(app.warning) == 0
    assert len(app.get("download_button")) == 0


def test_reversed_period_shows_error():
    app = run("en", "A")
    set_period(app, date(2027, 2, 1), date(2027, 1, 1))
    assert app.error[0].value == TEXTS["en"]["bad_period"]


def test_choices_survive_language_switch():
    app = run("en", "A")
    app.selectbox(key="room_A").set_value(4)
    set_period(app, date(2027, 1, 1), date(2027, 3, 1))
    app.radio(key="lang").set_value("da").run()
    assert app.selectbox(key="room_A").value == 4
    assert app.date_input(key="end").value == date(2027, 3, 1)


@pytest.mark.parametrize("label, room", [("Alle", None), ("4", 4)])
def test_room_label_from_browser_survives_language_switches(label, room):
    app = run("da", "A")
    # A browser sends the label, also for "all", where AppTest sends nothing.
    app.selectbox(key="room_A").set_value(label).run()
    assert not app.exception
    for lang in ("en", "da", "en", "da"):
        app.radio(key="lang").set_value(lang).run()
        assert not app.exception
        columns = 13 if room is None else 2
        assert app.dataframe[0].value.shape[1] == columns


def test_room_field_is_not_clearable_after_choosing_all_again():
    app = run("da", "A")
    for label in ("4", "Alle"):
        app.selectbox(key="room_A").set_value(label).run()
        # The browser offers to clear a field that has no default.
        assert app.selectbox(key="room_A").proto.HasField("default")
    assert app.dataframe[0].value.shape[1] == 13


@pytest.mark.parametrize("label, columns", [("Alle", 13), ("4", 2)])
def test_room_label_in_session_state_is_understood(label, columns):
    app = AppTest.from_file(APP, default_timeout=30)
    app.session_state["room_A"] = label
    app.run()
    assert not app.exception
    assert app.dataframe[0].value.shape[1] == columns
