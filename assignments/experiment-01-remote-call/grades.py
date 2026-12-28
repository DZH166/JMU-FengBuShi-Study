import csv
from pathlib import Path

DATA_PATH = Path(__file__).with_name("grades.csv")

with DATA_PATH.open(encoding="utf-8-sig", newline="") as source:
    GRADES = {
        row["student_id"]: int(row["grade"])
        for row in csv.DictReader(source)
    }


def find_grade(student_id: str) -> dict:
    grade = GRADES.get(student_id)
    if grade is None:
        return {"found": False}
    return {"found": True, "grade": grade}
