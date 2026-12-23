# Safai Saathi

A small web app for reporting missed garbage pickups in an area, so repeated misses show up clearly.

**Live app:** https://safai-saathi-8wikfpmkxblbrea2ljr9tp.streamlit.app/

## Problem

In some localities the garbage vehicle does not come regularly, and people dump waste on empty plots. A plain complaint button does not show where pickups are missed repeatedly. This app groups reports by area and date so a repeated miss in one area is easy to see.

## What it does

- Shows total reports and pending reports.
- Groups pending reports by area and missed pickup date.
- Lets a resident add a report with a form (area and missed date only; future dates not allowed, blank area rejected, and the same area with the same date cannot be reported twice).
- Lets staff sign in and mark a pending report as collected.
- Lets you download the current data as a CSV.
- Has an About section that explains what the app does and what it stores.

## How to read the numbers

- A **report** is one entry in the data. Two reports for the same area and date are not treated as two incidents: the app keeps one report per area and date.
- A **group** (same area and same missed date) is a possible missed pickup, not a confirmed one.
- **Collected** means a staff member marked it. It is a staff-reported update, not independent proof that the pickup happened.

## Data and privacy

- A report stores only the area name and the date the pickup was missed. No name, phone number, house number or photo.
- Reports are kept in a PostgreSQL database.
- Staff sign in with an email and password; passwords are stored hashed, never as plain text.

## Files

- `app.py`: the Streamlit web app
- `requirements.txt`: the Python packages the app needs
- `analyze.py`: prints total reports, pending reports and pending groups in the terminal
- `reports.csv`: sample data used by `analyze.py`

## Run it locally

```
pip install -r requirements.txt
python -m streamlit run app.py
```

The app needs a database connection in `.streamlit/secrets.toml` (a `postgresql` section).

## Limits

- A report is what a resident says happened. It is not a verified incident.
- "Collected" is a staff-reported update, not independent proof of collection.
- Anyone with the link can send a resident report; marking a pickup collected needs a staff account.
- The app is not connected to any municipality or government system, and it does not file a complaint there.
- Real use in an area would need talking to residents and sanitation staff and agreeing privacy rules with them.

## Tech

Python, pandas, Streamlit, PostgreSQL (SQLAlchemy).
