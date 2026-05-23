import sqlite3 as  sq
connect = sq.connect("database\healthcare.db")
cur = connect.cursor()
from agents.report_agent import report_agent
cur.execute(""" CREATE TABLE PATEINT_TABLE(
            ID INTEGER PRIMARY KEY AUTOINCREMENT,
            NAME TEXT NOT NULL ,
            AGE INTEGER,
            SYMPTOM TEXT,
            DIAGNOSE_REPORT TEXT,
            MEDICINE_REPORT TEXT,
            EMERGENCY_REPORT TEXT,
            FINAL_REPORT TEXT,
            LOCATION TEXT
            )
  """)
def patient_record(report):
    cur.execute("""INSERT INTO PATEINT_TABLE IF NOT EXIT(NAME,AGE,SYMPTOM,DIAGNOSE_REPORT,MEDICINE_REPORT,EMERGENCY_REPORT,FINAL_REPORT,LOACTION),VALUES() """)
    return report


