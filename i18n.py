"""Danish and English texts."""

from schedule import COMMON, KITCHEN, SHARED, STAIRCASES, Assignment, Duty

LANGUAGES = {"da": "Dansk", "en": "English"}

TEXTS = {
    "da": {
        "app_title": "Rengøringsplan for Skjoldhøjkollegiet",
        "staircase": "Opgang",
        "staircase_name": "{name}-opgang",
        "schedule_title": "Rengøringsplan for {name}-opgange",
        "tab_schedule": "Rengøringsplan",
        "tab_calendar": "Kalender",
        "week": "Uge",
        "room": "Værelse",
        "apartment": "Lejlighed",
        "date": "Dato",
        "task": "Opgave",
        KITCHEN: "Køkken",
        COMMON: "Fællesrum m.m.",
        SHARED: "Rengøring",
        "this_week": "Denne uge (uge {week}): {duties}",
        "no_duty": "Denne uge (uge {week}): ingen rengøring ifølge planen.",
        "week_53": "Planen dækker ikke uge 53 (mandag {dates}), så der er ingen "
        "rengøring i kalenderen for den uge.",
        "monday_note": "Rengøringsdagen er altid mandag i den nævnte uge.",
        "start": "Fra og med",
        "end": "Til og med",
        "all": "Alle",
        "bad_period": "Slutdatoen skal ligge på eller efter startdatoen.",
        "empty": "Der er ingen rengøring i den valgte periode.",
        "count": "Antal begivenheder: {count}",
        "download": "Hent kalenderfil (.ics)",
        "event": "Rengøring",
        "filename": "rengoering",
    },
    "en": {
        "app_title": "Cleaning schedule for Skjoldhøjkollegiet",
        "staircase": "Staircase",
        "staircase_name": "{name}-staircase",
        "schedule_title": "Cleaning schedule for {name}-staircases",
        "tab_schedule": "Schedule",
        "tab_calendar": "Calendar",
        "week": "Week",
        "room": "Room",
        "apartment": "Apartment",
        "date": "Date",
        "task": "Task",
        KITCHEN: "Kitchen",
        COMMON: "Common room etc.",
        SHARED: "Cleaning",
        "this_week": "This week (week {week}): {duties}",
        "no_duty": "This week (week {week}): no cleaning according to the schedule.",
        "week_53": "The schedule does not cover week 53 (Monday {dates}), so the "
        "calendar has no cleaning for that week.",
        "monday_note": "Cleaning day is always the Monday of the given week.",
        "start": "From",
        "end": "To (inclusive)",
        "all": "All",
        "bad_period": "The end date must be on or after the start date.",
        "empty": "There is no cleaning in the chosen period.",
        "count": "Number of events: {count}",
        "download": "Download calendar file (.ics)",
        "event": "Cleaning",
        "filename": "cleaning",
    },
}


def text(lang: str, key: str, **values: object) -> str:
    return TEXTS[lang][key].format(**values)


def unit_name(lang: str, staircase: str) -> str:
    """'Room' for A and D, 'Apartment' for B."""
    split = STAIRCASES[staircase].split_tasks
    return text(lang, "room" if split else "apartment")


def rooms_label(lang: str, staircase: str, rooms: tuple[int, ...]) -> str:
    return f"{unit_name(lang, staircase)} {'+'.join(map(str, rooms))}"


def duty_label(lang: str, staircase: str, item: Assignment | Duty) -> str:
    """For example 'Room 3: Kitchen', or 'Apartment 1+2'."""
    label = rooms_label(lang, staircase, item.rooms)
    return label if item.task == SHARED else f"{label}: {text(lang, item.task)}"
