# database.py — SQLite operations for CivicReport Pro
import sqlite3, os, hashlib
from datetime import datetime

DB_PATH = os.path.join(os.path.dirname(__file__), "civic_pro.db")


def get_conn():
    conn = sqlite3.connect(DB_PATH, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_conn()

    # Users table (citizens + admin)
    conn.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            name      TEXT NOT NULL,
            email     TEXT UNIQUE NOT NULL,
            password  TEXT NOT NULL,
            role      TEXT DEFAULT 'citizen',   -- citizen | admin
            joined    TEXT NOT NULL
        )
    """)

    # Complaints table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS complaints (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL,
            name        TEXT NOT NULL,
            email       TEXT NOT NULL,
            issue_type  TEXT NOT NULL,
            location    TEXT NOT NULL,
            description TEXT NOT NULL,
            image_path  TEXT,
            timestamp   TEXT NOT NULL,
            status      TEXT DEFAULT 'Pending',
            FOREIGN KEY(user_id) REFERENCES users(id)
        )
    """)

    # Feedback table
    conn.execute("""
        CREATE TABLE IF NOT EXISTS feedback (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id    INTEGER NOT NULL,
            rating     INTEGER NOT NULL,
            message    TEXT NOT NULL,
            timestamp  TEXT NOT NULL
        )
    """)

    conn.commit()

    # Seed default admin account
    admin_exists = conn.execute("SELECT id FROM users WHERE email='admin@civic.gov'").fetchone()
    if not admin_exists:
        conn.execute("""
            INSERT INTO users (name, email, password, role, joined)
            VALUES (?, ?, ?, 'admin', ?)
        """, ("Admin", "admin@civic.gov", hash_password("Admin@123"), datetime.now().strftime("%Y-%m-%d")))
        conn.commit()

    conn.close()


def hash_password(pw):
    return hashlib.sha256(pw.encode()).hexdigest()


# ── USER AUTH ─────────────────────────────────────────────────────────────────

def register_user(name, email, password):
    conn = get_conn()
    try:
        conn.execute(
            "INSERT INTO users (name, email, password, role, joined) VALUES (?,?,?,?,?)",
            (name, email, hash_password(password), "citizen", datetime.now().strftime("%Y-%m-%d"))
        )
        conn.commit()
        return True, "Registered successfully!"
    except sqlite3.IntegrityError:
        return False, "Email already registered."
    finally:
        conn.close()


def login_user(email, password):
    conn = get_conn()
    user = conn.execute(
        "SELECT * FROM users WHERE email=? AND password=?",
        (email, hash_password(password))
    ).fetchone()
    conn.close()
    return dict(user) if user else None


# ── COMPLAINTS ────────────────────────────────────────────────────────────────

def insert_complaint(user_id, name, email, issue_type, location, description, image_path=None):
    conn = get_conn()
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    cur = conn.execute("""
        INSERT INTO complaints (user_id, name, email, issue_type, location, description, image_path, timestamp)
        VALUES (?,?,?,?,?,?,?,?)
    """, (user_id, name, email, issue_type, location, description, image_path, ts))
    conn.commit()
    cid = cur.lastrowid
    conn.close()
    return cid


def get_complaints(status=None, issue_type=None, user_id=None):
    conn = get_conn()
    q = "SELECT * FROM complaints WHERE 1=1"
    p = []
    if status:     q += " AND status=?";     p.append(status)
    if issue_type: q += " AND issue_type=?"; p.append(issue_type)
    if user_id:    q += " AND user_id=?";    p.append(user_id)
    q += " ORDER BY id DESC"
    rows = conn.execute(q, p).fetchall()
    conn.close()
    return [dict(r) for r in rows]


def update_status(complaint_id, new_status):
    conn = get_conn()
    conn.execute("UPDATE complaints SET status=? WHERE id=?", (new_status, complaint_id))
    conn.commit()
    conn.close()


def get_stats():
    conn = get_conn()
    total    = conn.execute("SELECT COUNT(*) FROM complaints").fetchone()[0]
    pending  = conn.execute("SELECT COUNT(*) FROM complaints WHERE status='Pending'").fetchone()[0]
    progress = conn.execute("SELECT COUNT(*) FROM complaints WHERE status='In Progress'").fetchone()[0]
    resolved = conn.execute("SELECT COUNT(*) FROM complaints WHERE status='Resolved'").fetchone()[0]
    users    = conn.execute("SELECT COUNT(*) FROM users WHERE role='citizen'").fetchone()[0]
    by_cat   = conn.execute("SELECT issue_type, COUNT(*) as c FROM complaints GROUP BY issue_type").fetchall()
    by_day   = conn.execute("SELECT substr(timestamp,1,10) as day, COUNT(*) as c FROM complaints GROUP BY day ORDER BY day DESC LIMIT 7").fetchall()
    conn.close()
    return {
        "total": total, "pending": pending, "progress": progress,
        "resolved": resolved, "users": users,
        "by_cat":  {r["issue_type"]: r["c"] for r in by_cat},
        "by_day":  {r["day"]: r["c"] for r in by_day},
    }


# ── FEEDBACK ──────────────────────────────────────────────────────────────────

def insert_feedback(user_id, rating, message):
    conn = get_conn()
    ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    conn.execute("INSERT INTO feedback (user_id, rating, message, timestamp) VALUES (?,?,?,?)",
                 (user_id, rating, message, ts))
    conn.commit()
    conn.close()


def get_feedback():
    conn = get_conn()
    rows = conn.execute("""
        SELECT f.*, u.name FROM feedback f
        JOIN users u ON f.user_id = u.id
        ORDER BY f.id DESC
    """).fetchall()
    conn.close()
    return [dict(r) for r in rows]
