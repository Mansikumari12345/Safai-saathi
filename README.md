# Safai Saathi (Prototype)

A small demo for tracking missed garbage pickup reports by area. I built it to learn Python, pandas and Streamlit.

**This is a local prototype.** It uses synthetic demo data only. There is no login, no real users, and no connection to any municipality or government system.

## Problem

In some localities the garbage vehicle does not come regularly, and people dump waste on empty plots. A plain complaint button does not show where pickups are missed repeatedly. This prototype explores a simple way to group reports by area and date.

## What it does

- Shows total reports and pending reports.
- Groups pending reports by area and missed pickup date.
- Lets you add a demo report with a form (area, missed date; future dates not allowed, blank area rejected).
- Has a demo staff section to mark a pending report as collected.
- Lets you download the current data as a CSV.

## How to read the numbers

- A **report** is one entry in the data. Two reports for the same area and date may come from two people, or from one person twice. They are not verified as separate incidents.
- A **group** (same area and same missed date) is a possible missed pickup, not a confirmed one.
- **Collected** means a staff member marked it. It is a staff-reported update, not independent proof that the pickup happened.

## Files

- `reports.csv`: demo data (columns: report_id, report_date, area, missed_pickup_date, status, updated_date)
- `analyze.py`: prints total reports, pending reports and pending groups in the terminal
- `app.py`: the Streamlit web app

## Run it

1. Install Python 3.
2. In a terminal, inside this folder:

```
pip install pandas streamlit
python analyze.py
python -m streamlit run app.py
```

The app opens in your browser on localhost. The form and the staff button write to `reports.csv` in this folder.

## Limits

- Demo data only. Do not enter real people's names, phone numbers or addresses.
- No login, so anyone who opens the app can use the staff section.
- A CSV file is used instead of a database. It is fine for a demo, not for real use.
- Real use would need talking to residents and sanitation staff, a proper database, staff login and privacy rules. None of that is built.

## Tech

Python, pandas, Streamlit.
