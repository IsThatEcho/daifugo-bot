import aiosqlite

class DB:
    def __init__(self, path: str):
        self.path = path

    async def init(self):
        async with aiosqlite.connect(self.path) as db:
            await db.execute('''
                CREATE TABLE  IF NOT EXISTS users (
                    user_id INTEGER PRIMARY KEY,
                    elo INTEGER NOT NULL DEFAULT 1000,
                    legend_wins INTEGER NOT NULL DEFAULT 0
                )
            ''')
            await db.commit()

    async def ensure_user(self, user_id: int):
        async with aiosqlite.connect(self.path) as db:
            await db.execute('INSERT OR IGNORE INTO users(user_id) VALUES(?)', (user_id,))
            await db.commit()

    async def update_elo(self, user_id: int, delta: int):
        async with aiosqlite.connect(self.path) as db:
            await db.execute('UPDATE users SET elo = elo + ? WHERE user_id = ?', (delta, user_id))
            await db.commit()

    async def reset_user(self, user_id: int):
        async with aiosqlite.connect(self.path) as db:
            await db.execute('UPDATE users SET elo=1000, legend_wins=0 WHERE user_id=?', (user_id,))
            await db.commit()

    async def add_legend_win(self, user_id: int):
        async with aiosqlite.connect(self.path) as db:
            await db.execute('UPDATE users SET legend_wins = legend_wins + 1 WHERE user_id=?', (user_id,))
            await db.commit()

    async def get_legend_wins(self, user_id: int) -> int:
        async with aiosqlite.connect(self.path) as db:
            async with db.execute('SELECT legend_wins FROM users WHERE user_id=?', (user_id,)) as cur:
                row = await cur.fetchone()
                return row[0] if row else 0

class Difficulty:
    BEGINNER='beginner'
    NORMAL='normal'
    HARD='hard'
    ELITE='elite'
    LEGEND='legend'
    GHOST='ghost'
