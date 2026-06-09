import sqlite3
from sqlite3 import Error

DB = "database.db"

CREATE_PROJECTS_SQL = """
CREATE TABLE IF NOT EXISTS projects (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  nazwa TEXT NOT NULL,
  start_date TEXT,
  end_date TEXT
);
"""

CREATE_TASKS_SQL = """
CREATE TABLE IF NOT EXISTS tasks (
  id INTEGER PRIMARY KEY AUTOINCREMENT,
  project_id INTEGER NOT NULL,
  nazwa TEXT NOT NULL,
  opis TEXT,
  status TEXT NOT NULL,
  start_date TEXT,
  end_date TEXT,
  FOREIGN KEY (project_id) REFERENCES projects (id)
);
"""

def create_connection(db_file):
    try:
        conn = sqlite3.connect(db_file)
        return conn
    except Error as e:
        print("Connection error:", e)
        return None

def execute_sql(conn, sql):
    try:
        cur = conn.cursor()
        cur.execute(sql)
    except Error as e:
        print("SQL error:", e)

def add_project(conn, project):
    sql = "INSERT INTO projects (nazwa, start_date, end_date) VALUES (?, ?, ?)"
    cur = conn.cursor()
    cur.execute(sql, project)
    conn.commit()
    return cur.lastrowid

def add_task(conn, task):
    sql = "INSERT INTO tasks (project_id, nazwa, opis, status, start_date, end_date) VALUES (?, ?, ?, ?, ?, ?)"
    cur = conn.cursor()
    cur.execute(sql, task)
    conn.commit()
    return cur.lastrowid

def select_all(conn, table):
    cur = conn.cursor()
    cur.execute(f"SELECT * FROM {table}")
    return cur.fetchall()

def update(conn, table, row_id, **kwargs):
    params = ", ".join([f"{k} = ?" for k in kwargs])
    values = tuple(kwargs.values()) + (row_id,)
    sql = f"UPDATE {table} SET {params} WHERE id = ?"
    cur = conn.cursor()
    cur.execute(sql, values)
    conn.commit()
    return cur.rowcount

def delete_where(conn, table, **kwargs):
    qs = " AND ".join([f"{k} = ?" for k in kwargs])
    values = tuple(kwargs.values())
    sql = f"DELETE FROM {table} WHERE {qs}"
    cur = conn.cursor()
    cur.execute(sql, values)
    conn.commit()
    return cur.rowcount

if __name__ == "__main__":
    conn = create_connection(DB)
    execute_sql(conn, CREATE_PROJECTS_SQL)
    execute_sql(conn, CREATE_TASKS_SQL)

    pid = add_project(conn, ("Powtórka z angielskiego", "2020-05-11 00:00:00", "2020-05-13 00:00:00"))
    tid = add_task(conn, (pid, "Czasowniki regularne", "Zapamiętaj str.30", "started", "2020-05-11 12:00:00", "2020-05-11 15:00:00"))

    print("Projects:", select_all(conn, "projects"))
    print("Tasks:", select_all(conn, "tasks"))

    update(conn, "tasks", tid, status="ended")
    print("After update:", select_all(conn, "tasks"))

    delete_where(conn, "tasks", id=tid)
    print("After delete:", select_all(conn, "tasks"))

    conn.close()
