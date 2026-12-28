import grpc

import grade_pb2
import grade_pb2_grpc
from grade_checks import run_queries


def lookup(stub, student_id):
    request = grade_pb2.GradeRequest(student_id=student_id)
    reply = stub.ReadGrade(request, timeout=3)
    if not reply.found:
        return {"found": False}
    return {"found": True, "grade": reply.grade}


if __name__ == "__main__":
    with grpc.insecure_channel("127.0.0.1:8614") as channel:
        stub = grade_pb2_grpc.GradeServiceStub(channel)
        run_queries(lambda student_id: lookup(stub, student_id))
