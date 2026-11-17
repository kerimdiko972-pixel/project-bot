import os, asyncio
import asyncpg
from aiogram import Bot, Dispatcher
from aiogram.filters import CommandStart
from aiogram.types import Message

TOKEN = os.environ["BOT_TOKEN"]
DB_URL = os.environ["DATABASE_URL"]

bot = Bot(TOKEN)
dp = Dispatcher()
pool = None

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    tg_id       BIGINT PRIMARY KEY,
    username    TEXT,
    first_name  TEXT,
    balance     BIGINT NOT NULL DEFAULT 0,
    created_at  TIMESTAMPTZ NOT NULL DEFAULT now(),
    last_seen   TIMESTAMPTZ NOT NULL DEFAULT now()
);
"""

@dp.message(CommandStart())
async def start(m: Message):
    await pool.execute(
        """INSERT INTO users (tg_id, username, first_name)
           VALUES ($1,$2,$3)
           ON CONFLICT (tg_id) DO UPDATE SET last_seen = now()""",
        m.from_user.id, m.from_user.username, m.from_user.first_name)
    await m.answer("Привет! Ты записан в базу ✅")

async def main():
    global pool
    pool = await asyncpg.create_pool(DB_URL)
    await pool.execute(SCHEMA)  # таблицы создаются автоматически при запуске
    await dp.start_polling(bot)

asyncio.run(main())
