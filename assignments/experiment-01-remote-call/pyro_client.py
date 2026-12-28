from Pyro5.api import Proxy

from grade_checks import run_queries

URI = "PYRO:dzh.grade.202321396122@127.0.0.1:8613"


if __name__ == "__main__":
    with Proxy(URI) as proxy:
        proxy._pyroTimeout = 3
        run_queries(proxy.lookup_grade_dzh6122)
