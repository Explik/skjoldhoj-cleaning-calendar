"""Danish and English texts."""

from schedule import COMMON, KITCHEN, SHARED, STAIRCASES, Assignment, Duty

LANGUAGES = {"da": "Dansk", "en": "English"}

TEXTS = {
    "da": {
        "app_title": "Rengøringsplan for Skjoldhøjkollegiet",
        "last_revision": "Sidst revideret: {date}",
        "staircase": "Opgang",
        "staircase_name": "{name}-opgang",
        "schedule_title": "Rengøringsplan for {name}-opgange",
        "calendar_title": "Eksporter til kalender",
        "preview": "Vis begivenheder ({count})",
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
        # The backslash keeps Markdown from turning the asterisk into a bullet.
        "monday_note": "\\* Rengøringskontrollen er tirsdag morgen, så der gøres "
        "normalt rent om mandagen.",
        "start": "Fra og med",
        "end": "Til og med",
        "all": "Alle",
        "bad_period": "Slutdatoen skal ligge på eller efter startdatoen.",
        "empty": "Der er ingen rengøring i den valgte periode.",
        "download": "Download fil (.ics)",
        "event": "Rengøring",
        "filename": "rengoering",
    },
    "en": {
        "app_title": "Cleaning schedule for Skjoldhøjkollegiet",
        "last_revision": "Last revised: {date}",
        "staircase": "Staircase",
        "staircase_name": "{name}-staircase",
        "schedule_title": "Cleaning schedule for {name}-staircases",
        "calendar_title": "Export to calendar",
        "preview": "Show events ({count})",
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
        "monday_note": "\\* Cleaning inspection is Tuesday morning, so cleaning is "
        "usually done on Monday.",
        "start": "From",
        "end": "To (inclusive)",
        "all": "All",
        "bad_period": "The end date must be on or after the start date.",
        "empty": "There is no cleaning in the chosen period.",
        "download": "Download file (.ics)",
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
