import pandas as pd

reports = pd.read_csv("reports.csv")
print("Total reports:", len(reports))

pending = reports[reports["status"] == "pending"]
print("Pending reports:", len(pending))
print(pending.groupby(["area", "missed_pickup_date"]).size())