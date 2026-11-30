import streamlit as st
import pandas as pd

st.title("Safai Saathi (Demo)")
st.caption("Prototype - abhi sirf dummy data, real residents ka data nahi")

reports = pd.read_csv("reports.csv")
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
        new_id = int(reports["report_id"].max()) + 1
        new_row = {
            "report_id": new_id,
            "report_date": today.strftime("%Y-%m-%d"),
            "area": area.strip(),
            "missed_pickup_date": missed_date.strftime("%Y-%m-%d"),
            "status": "pending",
            "updated_date": ""
        }
        reports = pd.concat([reports, pd.DataFrame([new_row])], ignore_index=True)
        reports.to_csv("reports.csv", index=False)
        st.session_state["last_added"] = new_id
        st.rerun()

if "last_added" in st.session_state:
    st.success("Report " + str(st.session_state["last_added"]) + " add ho gayi, status pending.")
    del st.session_state["last_added"]

st.subheader("Staff update (demo)")
st.caption("Demo mein koi staff login nahi hai. Asli app mein ye section sirf authorized staff ke liye hoga.")

pending_ids = reports[reports["status"] == "pending"]["report_id"].tolist()

if len(pending_ids) == 0:
    st.caption("Koi pending report nahi hai.")
else:
    with st.form("staff_form"):
        pending_rows = reports[reports["status"] == "pending"]
        options = []
        for _, r in pending_rows.iterrows():
            options.append(str(r["report_id"]) + " - " + r["area"] + " (missed: " + str(r["missed_pickup_date"]) + ")")
        choice = st.selectbox("Pending report chuno (number - area - date)", options)
        report_no = int(choice.split(" - ")[0])

        collect = st.form_submit_button("Collected mark karo")

    if collect:
        reports.loc[reports["report_id"] == report_no, "status"] = "collected"
        reports.loc[reports["report_id"] == report_no, "updated_date"] = today.strftime("%Y-%m-%d")
        reports.to_csv("reports.csv", index=False)
        st.session_state["last_collected"] = int(report_no)
        st.rerun()

if "last_collected" in st.session_state:
    st.success("Report " + str(st.session_state["last_collected"]) + " collected mark ho gayi (staff-reported update, independently verified nahi).")
    del st.session_state["last_collected"]

st.subheader("Data download (demo)")
st.caption("Ye button wahi current data deta hai jo app ne reports.csv se padha hai.")

csv_data = reports.to_csv(index=False)
st.download_button("reports.csv download karo", csv_data, file_name="reports.csv", mime="text/csv")
