import json
import sys
from urllib.error import HTTPError
from urllib.parse import urlencode
from urllib.request import Request, urlopen

from grade_checks import CASES, expected_result

URL = "http://127.0.0.1:8611/grade"


def show_query(method, student_id):
    fields = urlencode({"student_id": student_id})
    if method == "GET":
        request = Request(f"{URL}?{fields}", method="GET")
    else:
        request = Request(
            URL,
            data=fields.encode(),
            headers={"Content-Type": "application/x-www-form-urlencoded"},
            method="POST",
        )
    try:
        response = urlopen(request, timeout=3)
    except HTTPError as error:
        response = error
    with response:
        status, result = response.code, json.load(response)
    print(f"{method:<4} {student_id or '<empty>'} -> {status} {result}")
    return status, result


if __name__ == "__main__":
    for method in ("GET", "POST"):
        query_cases = tuple((student_id, grade) for student_id, grade in CASES)
        if len(sys.argv) > 1:
            query_cases = tuple((student_id, None) for student_id in sys.argv[1:])
        for student_id, grade in query_cases:
            status, result = show_query(method, student_id)
            if len(sys.argv) == 1:
                assert status == (200 if grade is not None else 404)
                assert result == expected_result(grade)
        if len(sys.argv) == 1:
            assert show_query(method, "") == (400, {"error": "student_id is required"})
