from Pyro5.api import Daemon, expose

from grades import find_grade


class DongGradeDesk6122:
    @expose
    def lookup_grade_dzh6122(self, student_id):
        return find_grade(student_id)


if __name__ == "__main__":
    with Daemon(host="127.0.0.1", port=8613) as daemon:
        uri = daemon.register(
            DongGradeDesk6122(), objectId="dzh.grade.202321396122"
        )
        print(f"Pyro5 server ready at {uri}", flush=True)
        daemon.requestLoop()
