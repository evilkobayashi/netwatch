import sqlite3, time

DB = "netwatch.db"

def init_db():
    with sqlite3.connect(DB) as cx:
        cx.execute("""
            CREATE TABLE IF NOT EXISTS hosts (
                ip TEXT PRIMARY KEY,
                hostname TEXT,
                status INTEGER DEFAULT 1,
                latency_ms REAL,
                uptime_pct REAL DEFAULT 100,
                last_seen INTEGER,
                total_checks INTEGER DEFAULT 0,
                up_checks INTEGER DEFAULT 0
            )
        """)
        cx.execute("""
            CREATE TABLE IF NOT EXISTS events (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                ip TEXT,
                event TEXT,
                ts INTEGER
            )
        """)

def upsert_host(ip: str, hostname: str, alive: bool, latency: float | None):
    ts = int(time.time())
    with sqlite3.connect(DB) as cx:
        row = cx.execute("SELECT total_checks, up_checks FROM hosts WHERE ip=?", (ip,)).fetchone()
        total = (row[0] if row else 0) + 1
        up = (row[1] if row else 0) + (1 if alive else 0)
        uptime = round(up / total * 100, 1)
        cx.execute("""
            INSERT INTO hosts (ip, hostname, status, latency_ms, uptime_pct, last_seen, total_checks, up_checks)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            ON CONFLICT(ip) DO UPDATE SET
                hostname=excluded.hostname, status=excluded.status,
                latency_ms=excluded.latency_ms, uptime_pct=excluded.uptime_pct,
                last_seen=excluded.last_seen, total_checks=excluded.total_checks,
                up_checks=excluded.up_checks
        """, (ip, hostname, int(alive), latency, uptime, ts, total, up))

def get_hosts():
    with sqlite3.connect(DB) as cx:
        cx.row_factory = sqlite3.Row
        rows = cx.execute("SELECT * FROM hosts ORDER BY ip").fetchall()
        return [dict(r) for r in rows]
