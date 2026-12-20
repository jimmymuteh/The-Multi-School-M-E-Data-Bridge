from pathlib import Path
import pandas as pd

RAW_DIR = Path("data/raw_schools")
RAW_DIR.mkdir(parents=True, exist_ok=True)

school_a = pd.DataFrame(
    [
        {"ADM_NO": "UPI-101", "Full Name": "brian mwangi", "School": "rwangondu jss", "Class": "g8", "Attendance %": "92%", "Score": 74, "Date": "2026-11-18"},
        {"ADM_NO": "UPI-102", "Full Name": "mercy njeri", "School": "rwangondu jss", "Class": "Grade 8", "Attendance %": "88", "Score": 145, "Date": "2026-11-18"},
        {"ADM_NO": "", "Full Name": "kevin otieno", "School": "rwangondu jss", "Class": "9", "Attendance %": "79%", "Score": 61, "Date": "not-a-date"},
    ]
)

school_b = pd.DataFrame(
    [
        {"Learner_ID": "upi-101", "Learner_Name": "brian mwangi", "Institution": "sagana valley", "Level": "grade8", "Attendance": "95", "Avg_Score": 78, "Reporting_Date": "18/11/2026"},
        {"Learner_ID": "UPI-204", "Learner_Name": "faith kamau", "Institution": "sagana valley", "Level": "Grade 7", "Attendance": "112", "Avg_Score": 68, "Reporting_Date": "2026-11-18"},
        {"Learner_ID": "UPI-205", "Learner_Name": "david kiprop", "Institution": "sagana valley", "Level": "Grade 9", "Attendance": "84%", "Avg_Score": 55, "Reporting_Date": "2026-11-18"},
    ]
)

school_a.to_excel(RAW_DIR / "school_a_term3.xlsx", index=False)
school_b.to_excel(RAW_DIR / "school_b_term3.xlsx", index=False)
print("Generated mock school Excel files.")