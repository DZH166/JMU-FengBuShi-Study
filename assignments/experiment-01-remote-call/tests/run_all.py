import argparse
from pathlib import Path
from queue import Empty, Queue
import subprocess
import sys
from threading import Thread

ROOT = Path(__file__).resolve().parents[1]
SERVICES = ("http", "xmlrpc", "pyro", "grpc")


def run_service(service):
    with subprocess.Popen(
        [sys.executable, f"{service}_server.py"],
        cwd=ROOT,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
    ) as server:
        try:
            output = Queue()
            reader = Thread(
                target=lambda: output.put(server.stdout.readline()), daemon=True
            )
            reader.start()
            try:
                ready_line = output.get(timeout=8).strip()
            except Empty as error:
                raise RuntimeError(f"{service} startup timed out") from error
            if not ready_line:
                raise RuntimeError(f"{service} stopped before startup")
            print(ready_line, flush=True)
            subprocess.run(
                [sys.executable, f"{service}_client.py"],
                cwd=ROOT,
                check=True,
                timeout=15,
            )
        finally:
            if server.poll() is None:
                server.terminate()
                try:
                    server.wait(timeout=3)
                except subprocess.TimeoutExpired:
                    server.kill()
    print(f"[PASS] {service}", flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("service", nargs="?", choices=SERVICES)
    args = parser.parse_args()
    chosen = (args.service,) if args.service else SERVICES
    if "grpc" in chosen:
        subprocess.run(
            [sys.executable, "-m", "grpc_tools.protoc", "-I.",
             "--python_out=.", "--grpc_python_out=.", "grade.proto"],
            cwd=ROOT,
            check=True,
            timeout=20,
        )
        print("Generated grade_pb2.py and grade_pb2_grpc.py", flush=True)
    for service in chosen:
        run_service(service)
    print(f"{len(chosen)}/{len(chosen)} checks passed.")
