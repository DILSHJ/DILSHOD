import aiosqlite
from datetime import datetime

DB_PATH = "progress.db"

async def init_db():
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("""
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY,
            tg_id INTEGER UNIQUE,
            started_at TEXT,
            day INTEGER DEFAULT 1
        )""")
        await db.commit()

async def add_user(tg_id):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (tg_id, started_at, day) VALUES (?, ?, ?)",
            (tg_id, datetime.utcnow().isoformat(), 1)
        )
        await db.commit()

async def get_user(tg_id):
    async with aiosqlite.connect(DB_PATH) as db:
        cur = await db.execute("SELECT day FROM users WHERE tg_id=?", (tg_id,))
        row = await cur.fetchone()
        return row[0] if row else None

async def set_user_day(tg_id, day):
    async with aiosqlite.connect(DB_PATH) as db:
        await db.execute("UPDATE users SET day=? WHERE tg_id=?", (day, tg_id))
        await db.commit()
