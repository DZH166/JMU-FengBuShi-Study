import sys

CASES = (
    ("202321396122", 92),
    ("000000000086", 86),
    ("000000000001", 0),
    ("000000000000", None),
)


def expected_result(grade):
    if grade is None:
        return {"found": False}
    return {"found": True, "grade": grade}


def run_queries(query):
    if len(sys.argv) > 1:
        for student_id in sys.argv[1:]:
            print(f"{student_id} -> {query(student_id)}")
        return

    for student_id, grade in CASES:
        result = query(student_id)
        print(f"{student_id} -> {result}")
        assert result == expected_result(grade), (student_id, result)
