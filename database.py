import aiosqlite

DB_NAME = "data.db"

async def setup_db():
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute("""
            CREATE TABLE IF NOT EXISTS users(
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                is_vip INTEGER DEFAULT 0
            )
        """)
        await db.execute("""
            CREATE TABLE IF NOT EXISTS coupons(
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                text TEXT,
                date TEXT
            )
        """)
        await db.commit()

async def add_user(user_id, username):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT OR IGNORE INTO users (user_id, username) VALUES (?, ?)",
            (user_id, username)
        )
        await db.commit()

async def set_vip(user_id, vip):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "UPDATE users SET is_vip = ? WHERE user_id = ?",
            (vip, user_id)
        )
        await db.commit()

async def is_vip(user_id):
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute(
            "SELECT is_vip FROM users WHERE user_id = ?",
            (user_id,)
        )
        row = await cur.fetchone()
        return row and row[0] == 1

async def add_coupon(text, date):
    async with aiosqlite.connect(DB_NAME) as db:
        await db.execute(
            "INSERT INTO coupons (text, date) VALUES (?, ?)",
            (text, date)
        )
        await db.commit()

async def get_latest_coupon():
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute(
            "SELECT text FROM coupons ORDER BY id DESC LIMIT 1"
        )
        row = await cur.fetchone()
        return row[0] if row else None

async def get_coupon_history():
    async with aiosqlite.connect(DB_NAME) as db:
        cur = await db.execute("SELECT date, text FROM coupons ORDER BY id DESC")
        return await cur.fetchall()
