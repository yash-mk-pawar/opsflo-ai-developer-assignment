import sqlite3

DB_FILE = "database/maintenance.db"


def get_conn(db_file=DB_FILE):
    conn = sqlite3.connect(db_file)
    conn.row_factory = sqlite3.Row
    return conn


def init_table(db_file=DB_FILE):
    conn = get_conn(db_file)
    try:
        cur = conn.cursor()
        cur.execute("""
            CREATE TABLE IF NOT EXISTS maintenance_complaints (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                complaint TEXT NOT NULL,
                category TEXT NOT NULL,
                priority TEXT NOT NULL,
                created_at DATETIME NOT NULL
            )
        """)
        conn.commit()
    finally:
        conn.close()


def complaint_exists(complaint, db_file=DB_FILE):
    init_table(db_file)
    conn = get_conn(db_file)
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT id
            FROM maintenance_complaints
            WHERE LOWER(complaint) = LOWER(?)
            LIMIT 1
            """,
            (complaint.strip(),),
        )
        return cur.fetchone() is not None
    finally:
        conn.close()


def save_complaint(complaint, category, priority, created_at, db_file=DB_FILE):
    init_table(db_file)
    cleaned = complaint.strip()
    conn = get_conn(db_file)
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT id
            FROM maintenance_complaints
            WHERE LOWER(complaint) = LOWER(?)
            LIMIT 1
            """,
            (cleaned,),
        )
        existing = cur.fetchone()
        if existing is not None:
            return existing["id"]

        cur.execute(
            """
            INSERT INTO maintenance_complaints (complaint, category, priority, created_at)
            VALUES (?, ?, ?, ?)
            """,
            (cleaned, category, priority, created_at),
        )
        conn.commit()
        return cur.lastrowid
    finally:
        conn.close()


def get_complaints(limit=10, db_file=DB_FILE):
    init_table(db_file)
    conn = get_conn(db_file)
    try:
        cur = conn.cursor()
        cur.execute(
            """
            SELECT id, complaint, category, priority, created_at
            FROM maintenance_complaints
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        )
        return [dict(r) for r in cur.fetchall()]
    finally:
        conn.close()
