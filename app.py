import streamlit as st
import pandas as pd
from sqlalchemy import text

st.title("Safai Saathi (Demo)")
st.caption("Prototype - abhi sirf dummy data, real residents ka data nahi")

conn = st.connection("postgresql", type="sql")

reports = conn.query("SELECT * FROM reports ORDER BY report_id", ttl=0)
reports["updated_date"] = reports["updated_date"].apply(lambda v: "" if pd.isna(v) else str(v))

st.metric("Total reports", len(reports))

pending = reports[reports["status"] == "pending"]
st.metric("Pending reports", len(pending))

st.subheader("Area aur date ke hisaab se groups")
st.caption("Same area aur missed date ki reports ek group hain, verified incident nahi.")
groups = pending.groupby(["area", "missed_pickup_date"]).size().reset_index(name="report_count")
st.dataframe(groups)

st.subheader("Pending reports ki list")
st.dataframe(pending)
st.caption("Collected status staff ka update hai, collection ka independent proof nahi.")

st.subheader("Nayi report add karo (demo)")

today = pd.Timestamp.today().date()

with st.form("report_form"):
    area = st.text_input("Area ka naam")
    missed_date = st.date_input("Kaunsi date pickup miss hui", max_value=today)
    submit = st.form_submit_button("Report add karo")

if submit:
    if area.strip() == "":
        st.warning("Area ka naam likhna zaroori hai.")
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
    st.success("Report add ho gayi: " + st.session_state["last_added"] + ", status pending.")
    del st.session_state["last_added"]

st.subheader("Staff update (demo)")
st.caption("Demo mein koi staff login nahi hai. Asli app mein ye section sirf authorized staff ke liye hoga.")

pending_rows = reports[reports["status"] == "pending"]

if len(pending_rows) == 0:
    st.caption("Koi pending report nahi hai.")
else:
    options = []
    for _, r in pending_rows.iterrows():
        options.append(str(r["report_id"]) + " - " + r["area"] + " (missed: " + str(r["missed_pickup_date"]) + ")")

    with st.form("staff_form"):
        choice = st.selectbox("Pending report chuno (number - area - date)", options)
        report_no = int(choice.split(" - ")[0])
        collect = st.form_submit_button("Collected mark karo")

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
    st.success("Report " + str(st.session_state["last_collected"]) + " collected mark ho gayi (staff-reported update, independently verified nahi).")
    del st.session_state["last_collected"]

st.subheader("Data download (demo)")
st.caption("Ye button database se aaya current data deta hai.")

csv_data = reports.to_csv(index=False)
st.download_button("reports.csv download karo", csv_data, file_name="reports.csv", mime="text/csv")
