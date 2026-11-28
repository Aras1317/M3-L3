import sqlite3

DATABASE = "portfolio.db"


class DB_Manager:

    def __init__(self, database: str = DATABASE):
        self.database = database

    def _connect(self):
        return sqlite3.connect(self.database)

    def create_tables(self):
        with self._connect() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS projects (
                    project_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    user_id INTEGER NOT NULL,
                    project_name TEXT NOT NULL,
                    description TEXT,
                    url TEXT,
                    status_id INTEGER,
                    FOREIGN KEY(status_id) REFERENCES status(status_id)
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS status (
                    status_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    status_name TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS skills (
                    skill_id INTEGER PRIMARY KEY AUTOINCREMENT,
                    skill_name TEXT NOT NULL
                )
            """)
            conn.execute("""
                CREATE TABLE IF NOT EXISTS project_skills (
                    project_id INTEGER,
                    skill_id INTEGER,
                    FOREIGN KEY(project_id) REFERENCES projects(project_id),
                    FOREIGN KEY(skill_id) REFERENCES skills(skill_id)
                )
            """)

            if conn.execute("SELECT COUNT(*) FROM status").fetchone()[0] == 0:
                conn.executemany(
                    "INSERT INTO status (status_name) VALUES (?)",
                    [("Planlanıyor",), ("Devam Ediyor",), ("Tamamlandı",)],
                )

            if conn.execute("SELECT COUNT(*) FROM skills").fetchone()[0] == 0:
                conn.executemany(
                    "INSERT INTO skills (skill_name) VALUES (?)",
                    [("Python",), ("Discord.py",), ("SQLite",)],
                )

    def insert_project(self, user_id: int, project_name: str, description: str, url: str, status_id: int) -> int:
        with self._connect() as conn:
            cur = conn.execute(
                "INSERT INTO projects (user_id, project_name, description, url, status_id) VALUES (?, ?, ?, ?, ?)",
                (user_id, project_name, description, url, status_id),
            )
            return cur.lastrowid

    def get_projects(self, user_id: int) -> list:
        with self._connect() as conn:
            return conn.execute(
                """SELECT p.project_id, p.project_name, p.description, p.url, s.status_name
                   FROM projects p
                   LEFT JOIN status s ON p.status_id = s.status_id
                   WHERE p.user_id = ?
                   ORDER BY p.project_id DESC""",
                (user_id,),
            ).fetchall()

    def update_project(self, project_id: int, status_id: int) -> None:
        with self._connect() as conn:
            conn.execute(
                "UPDATE projects SET status_id = ? WHERE project_id = ?",
                (status_id, project_id),
            )

    def delete_project(self, project_id: int) -> None:
        with self._connect() as conn:
            conn.execute("DELETE FROM project_skills WHERE project_id = ?", (project_id,))
            conn.execute("DELETE FROM projects WHERE project_id = ?", (project_id,))

    def insert_skill(self, project_id: int, skill_id: int) -> None:
        with self._connect() as conn:
            conn.execute(
                "INSERT INTO project_skills (project_id, skill_id) VALUES (?, ?)",
                (project_id, skill_id),
            )

    def get_statuses(self) -> list:
        with self._connect() as conn:
            return conn.execute("SELECT status_id, status_name FROM status").fetchall()


if __name__ == "__main__":
    manager = DB_Manager()
    manager.create_tables()

    user_id = 1001
    p1 = manager.insert_project(user_id, "Pokemon Botu", "Kalitimli Discord Oyunu", "https://github.com/Aras1317/M1-L3/blob/master/bot.py", 3)
    p2 = manager.insert_project(user_id, "Sinav Botu", "Discord Butonlu Quiz", "https://github.com/Aras1317/S-nav-Quiz-Botu/blob/main/logic.py", 3)
    p3 = manager.insert_project(user_id, "Cevirmen Botu", "Canli Tercuman", "https://github.com/Aras1317/M7-l4", 3)

    manager.insert_skill(p1, 1)
    manager.insert_skill(p1, 2)

    for p in manager.get_projects(user_id):
        print(p[0], p[1], p[4], p[3])

    print("Testler tamamlandi.")
