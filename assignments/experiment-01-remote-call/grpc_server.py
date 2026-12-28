from concurrent import futures

import grpc

import grade_pb2
import grade_pb2_grpc
from grades import find_grade


class GradeService(grade_pb2_grpc.GradeServiceServicer):
    def ReadGrade(self, request, context):
        result = find_grade(request.student_id)
        if not result["found"]:
            return grade_pb2.GradeReply(found=False)
        return grade_pb2.GradeReply(found=True, grade=result["grade"])


if __name__ == "__main__":
    server = grpc.server(futures.ThreadPoolExecutor(max_workers=4))
    grade_pb2_grpc.add_GradeServiceServicer_to_server(GradeService(), server)
    server.add_insecure_port("127.0.0.1:8614")
    server.start()
    print("gRPC server ready at 127.0.0.1:8614", flush=True)
    try:
        server.wait_for_termination()
    finally:
        server.stop(0).wait()
