# Skjoldhøj cleaning calendar

A Streamlit app with the cleaning schedules for staircases A, B and D at
Skjoldhøjkollegiet, in Danish and English. It shows each schedule in the same
layout as the official PDF (revision 11 November 2010) and exports the duties
as an `.ics` calendar file for a chosen period and room.

## Run

```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
streamlit run app.py
```

Tests: `pip install -r requirements-dev.txt`, then `pytest`.

## Calendar file

Each room (or apartment group in B) gets one recurring event per ISO year, so
its duties can be edited or deleted together. The rotation starts over in week
1, so a series never crosses New Year. In A and D, the occurrences where the
task differs from the first one are stored as exceptions with their own title.
B's week 51 breaks the rotation and is a separate event.

Importing another period of the same year may replace the earlier series.

## The pattern

Every schedule is an ordered list of groups taking turns, one per cleaning week.

| | A | D | B |
|---|---|---|---|
| Groups | rooms 1+2, 3+4 … 11+12 | rooms 3+4, 5+6 … 13+14 | apartments 1+2, 3, 4+5, 6, 7+8 |
| Cleaning weeks | 1–52 | 1–52 | odd weeks 1–51 |
| Turn `t` | `week - 2` | `week - 2` | `(week - 1) / 2` |
| On duty | `groups[t mod 6]` | `groups[t mod 6]` | `groups[t mod 5]` |
| Tasks | kitchen + common room, swapped when `floor(t / 6)` is odd | same as A | shared |

Special cases:

- **B, week 51** is apartments 4+5 in the PDF, although the rotation gives 1+2.
  The app follows the PDF.
- **Week 53** is not in the PDFs. The app creates no duty.

Weeks are ISO weeks, and the cleaning day is always the Monday. Week 1 can
therefore start in December.

The tables in `tests/fixtures` were extracted from the PDFs, not generated from
the pattern, so the tests check the pattern against the source.
