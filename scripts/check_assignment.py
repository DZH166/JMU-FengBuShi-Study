from pathlib import Path
import ast
import csv
import json

ROOT = Path(__file__).resolve().parents[1] / "assignments" / "experiment-01-remote-call"

with (ROOT / "grades.csv").open(encoding="utf-8-sig", newline="") as source:
    rows = list(csv.DictReader(source))
assert rows, "grades.csv is empty"
assert all(row["student_id"].isdigit() for row in rows)
assert any(row["student_id"] == "000000000086" for row in rows)
assert any(row["student_id"] == "000000000001" and row["grade"] == "0" for row in rows)

for path in ROOT.rglob("*.py"):
    if ".venv" not in path.parts and "__pycache__" not in path.parts:
        ast.parse(path.read_text(encoding="utf-8"), filename=str(path))

required = [
    "pyproject.toml", "grades.csv", "grades.py", "grade_checks.py",
    "http_server.py", "http_client.py", "xmlrpc_server.py", "xmlrpc_client.py",
    "pyro_server.py", "pyro_client.py", "grade.proto", "grpc_server.py",
    "grpc_client.py", "tests/run_all.py", "README.md",
]
for name in required:
    assert (ROOT / name).exists(), name

assignment = json.loads((ROOT.parent.parent / "dist" / "content" / "assignment-01.json").read_text(encoding="utf-8"))
assert len(assignment["implementations"]) == 4
print(json.dumps({"files": len(required), "students": len(rows), "syntax": "ok", "route": assignment["id"]}, ensure_ascii=False))
