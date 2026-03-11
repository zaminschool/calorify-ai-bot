import sqlite3
from datetime import datetime, timedelta


class Database:
    def __init__(self):
        self.conn = sqlite3.connect("calorify.db")
        self.cur = self.conn.cursor()
        self.create_tables()

    def create_tables(self):
        self.cur.execute("""CREATE TABLE IF NOT EXISTS users (
            user_id INTEGER PRIMARY KEY,
            lang TEXT,
            height INTEGER,
            weight INTEGER,
            target_weight INTEGER,
            daily_cal INTEGER,
            streak INTEGER DEFAULT 0,
            last_seen DATE,
            consumed_calories INTEGER DEFAULT 0
        )""")

        # Migratsiya: Agar eski baza bo'lsa, yangi ustunlarni qo'shish
        self.cur.execute("PRAGMA table_info(users)")
        cols = [col[1] for col in self.cur.fetchall()]
        if "consumed_calories" not in cols:
            self.cur.execute("ALTER TABLE users ADD COLUMN consumed_calories INTEGER DEFAULT 0")
        self.conn.commit()

    def get_user(self, uid):
        self.cur.execute("SELECT * FROM users WHERE user_id = ?", (uid,))
        user = self.cur.fetchone()

        # Kunlik reset mantiqi
        if user:
            today = str(datetime.now().date())
            last_seen = str(user[7]) if user[7] else ""

            if last_seen != today and last_seen != "":
                self.cur.execute("UPDATE users SET consumed_calories = 0, last_seen = ? WHERE user_id = ?",
                                 (today, uid))
                self.conn.commit()
                self.cur.execute("SELECT * FROM users WHERE user_id = ?", (uid,))
                user = self.cur.fetchone()
        return user

    def get_stats(self, uid):
        # Iste'molni o'qishdan oldin, kerak bo'lsa kunni yangilab nolga qaytaramiz
        self.get_user(uid)

        self.cur.execute("SELECT daily_cal, consumed_calories, lang FROM users WHERE user_id = ?", (uid,))
        res = self.cur.fetchone()
        if res:
            return {
                "daily_cal": int(res[0]) if res[0] else 0,
                "consumed": int(res[1]) if res[1] else 0,
                "lang": res[2]
            }
        return None

    def add_user(self, uid, lang, h, w, tw, cal):
        self.cur.execute("""
            INSERT OR REPLACE INTO users 
            (user_id, lang, height, weight, target_weight, daily_cal, streak, last_seen, consumed_calories) 
            VALUES (?, ?, ?, ?, ?, ?, 0, ?, 0)
        """, (uid, lang, h, w, tw, cal, datetime.now().date()))
        self.conn.commit()

    def add_consumed_calories(self, uid, amount):
        # XATOLIK SABABI SHU YERDA EDI: COALESCE ishlatilmagani uchun NULL ustiga qo'sholmayotgandi
        self.cur.execute("UPDATE users SET consumed_calories = COALESCE(consumed_calories, 0) + ? WHERE user_id = ?",
                         (amount, uid))
        self.conn.commit()

    def update_streak(self, uid):
        # Streakni hisoblashda last_seen'ni saqlab qolish
        self.cur.execute("SELECT streak, last_seen FROM users WHERE user_id = ?", (uid,))
        row = self.cur.fetchone()
        if not row: return

        current_streak = row[0] if row[0] else 0
        last_seen_str = row[1]
        today = datetime.now().date()

        new_streak = current_streak
        if last_seen_str:
            last_seen = datetime.strptime(str(last_seen_str), '%Y-%m-%d').date()
            if last_seen == today - timedelta(days=1):
                new_streak += 1
            elif last_seen < today - timedelta(days=1):
                new_streak = 1
        else:
            new_streak = 1

        self.cur.execute("UPDATE users SET streak = ? WHERE user_id = ?", (new_streak, uid))
        self.conn.commit()


db = Database()