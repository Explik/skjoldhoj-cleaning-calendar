"""Streamlit interface. Run with: streamlit run app.py"""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

from i18n import LANGUAGES, duty_label, rooms_label, text, unit_name
from ics_export import build_ics
from schedule import STAIRCASES, duties_for_week, duties_in_period

DATE_FORMAT = "%d/%m/%Y"
LAST_REVISION = date(2026, 12, 29)  # Update by hand when the app is revised.
SHADED = "background-color: rgba(128, 128, 128, 0.12)"
HIGHLIGHTED = "background-color: rgba(255, 193, 7, 0.35)"
# Pixels needed to show the longest cell text without cutting it off.
COLUMN_WIDTH = {"da": 118, "en": 138}


def schedule_table(staircase: str, lang: str, room: int | None = None) -> pd.DataFrame:
    """The schedule with the same rows and columns as the PDF, indexed by week.

    With a room, only its own column and the weeks it has a duty are included.
    """
    plan = STAIRCASES[staircase]
    groups = [(room,) for room in plan.rooms] if plan.split_tasks else plan.groups
    columns = {group: rooms_label(lang, staircase, group) for group in groups}
    if room is not None:
        columns = {rooms: name for rooms, name in columns.items() if room in rooms}

    week_column = text(lang, "week")
    rows = {}
    for week in plan.weeks:
        duties = [d for d in duties_for_week(staircase, week) if d.rooms in columns]
        if room is not None and not duties:
            continue
        row = {week_column: f"{week_column} {week}"} | dict.fromkeys(columns.values(), "")
        for item in duties:
            column = columns[item.rooms]
            row[column] = text(lang, item.task) if plan.split_tasks else column
        rows[week] = row
    return pd.DataFrame(list(rows.values()), index=list(rows))


def show_this_week(staircase: str, lang: str, current_week: int) -> None:
    today = duties_for_week(staircase, current_week)
    if today:
        duties = ", ".join(duty_label(lang, staircase, item) for item in today)
        st.info(text(lang, "this_week", week=current_week, duties=duties))
    elif current_week != 53:  # The PDFs do not cover week 53, so say nothing.
        st.info(text(lang, "no_duty", week=current_week))


def show_schedule(
    staircase: str, lang: str, room: int | None, current_week: int
) -> None:
    table = schedule_table(staircase, lang, room)
    title = text(lang, "schedule_title", name=staircase)
    if room is not None:
        title += f": {rooms_label(lang, staircase, (room,))}"

    def row_style(row: pd.Series) -> list[str]:
        if row.name == current_week:
            style = HIGHLIGHTED
        else:
            style = SHADED if table.index.get_loc(row.name) % 2 == 0 else ""
        return [style] * len(row)

    week_column, *duty_columns = table.columns
    column_config = {
        name: st.column_config.TextColumn(width=COLUMN_WIDTH[lang])
        for name in duty_columns
    }
    column_config[week_column] = st.column_config.TextColumn(width=80, pinned=True)

    # The key keeps it closed when the title changes.
    section = st.expander(title, expanded=True, key="schedule_open")
    section.dataframe(
        table.style.apply(row_style, axis=1),
        column_config=column_config,
        hide_index=True,
        height=35 * (len(table) + 1) + 3,  # Every row visible, like the PDF.
    )


def show_calendar(
    staircase: str, lang: str, room: int | None, today: date
) -> None:
    st.subheader(text(lang, "calendar_title"))
    left, right, _ = st.columns(3)  # Each as wide as the room field.
    start = left.date_input(
        text(lang, "start"), today, format="DD/MM/YYYY", key="start"
    )
    end = right.date_input(
        text(lang, "end"), today + timedelta(days=182), format="DD/MM/YYYY", key="end"
    )

    result = st.container()  # Keeps the note below whatever is shown here.
    st.caption(text(lang, "monday_note"))

    if start > end:
        result.error(text(lang, "bad_period"))
        return

    duties = duties_in_period(staircase, start, end, room)
    if not duties:
        result.info(text(lang, "empty"))
        return

    # The key keeps it open when the count in the title changes.
    title = text(lang, "preview", count=len(duties))
    with result.expander(title, key="events_open"):
        st.dataframe(
            pd.DataFrame(
                {
                    text(lang, "date"): duty.monday.strftime(DATE_FORMAT),
                    text(lang, "week"): duty.week,
                    unit_name(lang, staircase): "+".join(map(str, duty.rooms)),
                    text(lang, "task"): text(lang, duty.task),
                }
                for duty in duties
            ),
            hide_index=True,
        )

    suffix = "" if room is None else f"-{room}"
    st.download_button(
        text(lang, "download"),
        build_ics(duties, lang),
        file_name=f"{text(lang, 'filename')}-{staircase}{suffix}-{start}-{end}.ics",
        mime="text/calendar",
        type="primary",
    )


def main() -> None:
    st.set_page_config(page_title="Skjoldhøj", page_icon="🧹", layout="wide")
    # Filled in below, once the language is known.
    title = st.empty()
    revision = st.empty()
    lang = st.radio(
        "Sprog / Language",
        list(LANGUAGES),
        format_func=LANGUAGES.get,
        horizontal=True,
        key="lang",
    )
    staircase = st.radio(
        text(lang, "staircase"), list(STAIRCASES), horizontal=True, key="staircase"
    )
    controls, _, _ = st.columns(3)  # Keeps the field from filling the page.
    rooms = STAIRCASES[staircase].rooms
    choice = controls.selectbox(
        unit_name(lang, staircase),
        ["all", *rooms],  # Not None, which Streamlit treats as an empty field.
        format_func=lambda value: text(lang, "all") if value == "all" else str(value),
        key=f"room_{staircase}",
        filter_mode=None,  # No typing, so the field can never be emptied.
    )
    # Streamlit accepts and can return an option's label, such as "Alle" or
    # "4", instead of the option. Anything but a room number means all rooms.
    room = next((number for number in rooms if str(number) == str(choice)), None)
    title.title(text(lang, "app_title"))
    revision.caption(
        text(lang, "last_revision", date=LAST_REVISION.strftime(DATE_FORMAT))
    )

    # The server may run in another time zone than the residents.
    today = datetime.now(ZoneInfo("Europe/Copenhagen")).date()
    current_week = today.isocalendar().week
    show_this_week(staircase, lang, current_week)
    show_schedule(staircase, lang, room, current_week)
    show_calendar(staircase, lang, room, today)


main()
