import streamlit as st
import pandas as pd
from sqlalchemy import text

st.title("Safai Saathi (Demo)")
st.caption("Prototype - dummy data only, no real resident data")

conn = st.connection("postgresql", type="sql")

reports = conn.query("SELECT * FROM reports ORDER BY report_id", ttl=0)
reports["updated_date"] = reports["updated_date"].apply(lambda v: "" if pd.isna(v) else str(v))

today = pd.Timestamp.today().date()

mode = st.sidebar.radio("Who is using this app", ["Resident", "Staff (demo)"])

if mode == "Resident":
    st.metric("Total reports", len(reports))

    pending = reports[reports["status"] == "pending"]
    st.metric("Pending reports", len(pending))

    st.subheader("Groups by area and missed date")
    st.caption("Reports with the same area and missed date form one group. A group is not a verified incident.")
    groups = pending.groupby(["area", "missed_pickup_date"]).size().reset_index(name="report_count")
    st.dataframe(groups)

    st.subheader("Pending reports")
    st.dataframe(pending)
    st.caption("Collected is a staff-reported update, not independent proof that the pickup happened.")

    st.subheader("Add a new report (demo)")
    st.caption("What this form stores: only the area name and the date the pickup was missed. Do not write your name, phone number, house number, or anyone else's details.")

    with st.form("report_form"):
        area = st.text_input("Area name")
        missed_date = st.date_input("Which date was the pickup missed", max_value=today)
        agree = st.checkbox("I understand this is an unverified report about a missed pickup in my area, and it is not a complaint to the municipality.")
        submit = st.form_submit_button("Add report", disabled=not agree)

    if submit:
        if area.strip() == "":
            st.warning("Area name is required.")
        else:
            with conn.session as s:
                s.execute(
                    text("INSERT INTO reports (report_date, area, missed_pickup_date, status) "
                         "VALUES (:rd, :ar, :md, 'pending')"),
                    {"rd": today, "ar": area.strip(), "md": missed_date},
                )
                s.commit()
            st.session_state["last_added"] = area.strip()
            st.rerun()

    if "last_added" in st.session_state:
        st.success("Report added: " + st.session_state["last_added"] + ", status pending.")
        del st.session_state["last_added"]

    st.subheader("Download data (demo)")
    st.caption("This downloads the current data from the database.")
    csv_data = reports.to_csv(index=False)
    st.download_button("Download reports.csv", csv_data, file_name="reports.csv", mime="text/csv")

else:
    st.subheader("Staff login")
    st.caption("Prototype: dummy data only. Staff sign-in is real (Google), but this is not an official system.")    
    if not st.user.is_logged_in:
        st.button("Log in with Google", on_click=st.login)
        st.stop()

    try:
        email = st.user.email
    except Exception:
        email = ""

    try:
        allowed_emails = st.secrets["staff"]["emails"]
    except Exception:
        allowed_emails = []

    st.caption("Signed in as " + str(email))
    st.button("Log out", on_click=st.logout)

    if email == "":
        st.error("Google did not return an email address for this account, so it cannot be checked against the staff list.")
        st.stop()

    if email not in allowed_emails:
        st.error("This Google account is not on the staff list.")
        st.stop()

    pending_rows = reports[reports["status"] == "pending"]

    st.subheader("Pending reports")
    if len(pending_rows) == 0:
        st.caption("No pending reports.")
    else:
        st.dataframe(pending_rows)

        options = []
        for _, r in pending_rows.iterrows():
            options.append(str(r["report_id"]) + " - " + r["area"] + " (missed: " + str(r["missed_pickup_date"]) + ")")

        with st.form("staff_form"):
            choice = st.selectbox("Choose a pending report (number - area - date)", options)
            report_no = int(choice.split(" - ")[0])
            collect = st.form_submit_button("Mark as collected")

        if collect:
            with conn.session as s:
                s.execute(
                    text("UPDATE reports SET status = 'collected', updated_date = :d WHERE report_id = :i"),
                    {"d": today, "i": report_no},
                )
                s.commit()
            st.session_state["last_collected"] = report_no
            st.rerun()

    if "last_collected" in st.session_state:
        st.success("Report " + str(st.session_state["last_collected"]) + " marked as collected (staff-reported update, not independently verified).")
        del st.session_state["last_collected"]

    collected = reports[reports["status"] == "collected"]
    st.subheader("Collected reports")
    st.caption("These are staff updates, not independent proof of collection.")
    st.dataframe(collected)
    
