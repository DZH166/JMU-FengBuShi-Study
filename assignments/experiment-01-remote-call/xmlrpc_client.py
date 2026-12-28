from xmlrpc.client import ServerProxy

from grade_checks import run_queries


if __name__ == "__main__":
    with ServerProxy("http://127.0.0.1:8612/RPC2") as proxy:
        run_queries(proxy.query_grade)
