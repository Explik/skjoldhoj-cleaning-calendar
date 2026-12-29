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
    table = app.dataframe[0].value
    assert table.shape == shape
    assert table.iloc[0, 0] == ("Uge 1" if lang == "da" else "Week 1")
    if staircase == "D":
        assert list(table.columns[1:]) == [str(n) for n in range(3, 15)]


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
    assert len(app.get("download_button")) == 1


def test_week_53_shows_notice_and_no_download():
    app = run("en", "A")
    set_period(app, date(2026, 12, 28), date(2026, 12, 28))
    assert "28/12/2026" in app.warning[0].value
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
