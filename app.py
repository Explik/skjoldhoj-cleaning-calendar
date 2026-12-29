"""Streamlit interface. Run with: streamlit run app.py"""

from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

import pandas as pd
import streamlit as st

from i18n import LANGUAGES, duty_label, rooms_label, text, unit_name
from ics_export import build_ics
from schedule import STAIRCASES, duties_for_week, duties_in_period, week_53_mondays

DATE_FORMAT = "%d/%m/%Y"
SHADED = "background-color: rgba(128, 128, 128, 0.12)"
HIGHLIGHTED = "background-color: rgba(255, 193, 7, 0.35)"
# Pixels needed to show the longest cell text without cutting it off.
COLUMN_WIDTH = {"da": 118, "en": 138}


def schedule_table(staircase: str, lang: str) -> pd.DataFrame:
    """The schedule with the same rows and columns as the PDF."""
    plan = STAIRCASES[staircase]
    if plan.split_tasks:
        columns = {(room,): str(room) for room in plan.rooms}
    else:
        columns = {group: rooms_label(lang, staircase, group) for group in plan.groups}

    week_column = text(lang, "week")
    rows = []
    for week in plan.weeks:
        row = {week_column: f"{week_column} {week}"} | dict.fromkeys(columns.values(), "")
        for item in duties_for_week(staircase, week):
            column = columns[item.rooms]
            row[column] = text(lang, item.task) if plan.split_tasks else column
        rows.append(row)
    return pd.DataFrame(rows)


def show_schedule(staircase: str, lang: str, current_week: int) -> None:
    st.subheader(text(lang, "schedule_title", name=staircase))
    today = duties_for_week(staircase, current_week)
    if today:
        duties = ", ".join(duty_label(lang, staircase, item) for item in today)
        st.info(text(lang, "this_week", week=current_week, duties=duties))
    else:
        st.info(text(lang, "no_duty", week=current_week))
    st.caption(text(lang, "monday_note"))

    table = schedule_table(staircase, lang)
    weeks = STAIRCASES[staircase].weeks

    def row_style(row: pd.Series) -> list[str]:
        if weeks[row.name] == current_week:
            style = HIGHLIGHTED
        else:
            style = SHADED if row.name % 2 == 0 else ""
        return [style] * len(row)

    week_column, *duty_columns = table.columns
    column_config = {
        name: st.column_config.TextColumn(width=COLUMN_WIDTH[lang])
        for name in duty_columns
    }
    column_config[week_column] = st.column_config.TextColumn(width=80, pinned=True)

    st.dataframe(
        table.style.apply(row_style, axis=1),
        column_config=column_config,
        hide_index=True,
        height=35 * (len(table) + 1) + 3,  # Every row visible, like the PDF.
    )


def show_calendar(staircase: str, lang: str, today: date) -> None:
    st.caption(text(lang, "monday_note"))
    left, middle, right = st.columns(3)
    start = left.date_input(
        text(lang, "start"), today, format="DD/MM/YYYY", key="start"
    )
    end = middle.date_input(
        text(lang, "end"), today + timedelta(days=182), format="DD/MM/YYYY", key="end"
    )
    room = right.selectbox(
        unit_name(lang, staircase),
        [None, *STAIRCASES[staircase].rooms],
        format_func=lambda value: text(lang, "all") if value is None else str(value),
        key=f"room_{staircase}",
    )

    if start > end:
        st.error(text(lang, "bad_period"))
        return
    uncovered = week_53_mondays(start, end)
    if uncovered:
        dates = ", ".join(day.strftime(DATE_FORMAT) for day in uncovered)
        st.warning(text(lang, "week_53", dates=dates))

    duties = duties_in_period(staircase, start, end, room)
    if not duties:
        st.info(text(lang, "empty"))
        return

    st.write(text(lang, "count", count=len(duties)))
    suffix = "" if room is None else f"-{room}"
    st.download_button(
        text(lang, "download"),
        build_ics(duties, lang),
        file_name=f"{text(lang, 'filename')}-{staircase}{suffix}-{start}-{end}.ics",
        mime="text/calendar",
        type="primary",
    )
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


def main() -> None:
    st.set_page_config(page_title="Skjoldhøj", page_icon="🧹", layout="wide")
    lang = st.sidebar.radio(
        "Sprog / Language", list(LANGUAGES), format_func=LANGUAGES.get, key="lang"
    )
    staircase = st.sidebar.radio(
        text(lang, "staircase"), list(STAIRCASES), horizontal=True, key="staircase"
    )
    st.title(text(lang, "app_title"))

    # The server may run in another time zone than the residents.
    today = datetime.now(ZoneInfo("Europe/Copenhagen")).date()
    schedule_tab, calendar_tab = st.tabs(
        [text(lang, "tab_schedule"), text(lang, "tab_calendar")]
    )
    with schedule_tab:
        show_schedule(staircase, lang, today.isocalendar().week)
    with calendar_tab:
        show_calendar(staircase, lang, today)


main()
