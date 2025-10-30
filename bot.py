import os
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from dotenv import load_dotenv
from database import add_user, get_user, set_user_day
from tasks_data import DAY_TASKS

load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))



# 1️⃣ .env fayldan ma’lumotlarni yuklash
load_dotenv()

# 2️⃣ Tokenni olish (.env faylda BOT_TOKEN=... deb yozilgan bo‘lishi kerak)
BOT_TOKEN = os.getenv("BOT_TOKEN")
# print("BOT_TOKEN qiymati:", BOT_TOKEN)
# 3️⃣ Token tekshirish (agar topilmasa — xatolik chiqaradi)
if not BOT_TOKEN:
    raise ValueError("❌ BOT_TOKEN .env faylda topilmadi! Iltimos, BOT_TOKEN=... deb yozing.")

# 4️⃣ Bot va Dispatcher obyektlarini yaratish
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()


# 🟢 /start komandasi
@dp.message(Command("start"))
async def cmd_start(msg: types.Message):
    await add_user(msg.from_user.id)
    await msg.answer(
        "👋 Assalomu alaykum!\n"
        "Siz 30 kunlik qat’iy intizom dasturini boshladingiz.\n"
        "Har kuni sizga yangi vazifa yuboriladi.\n\n"
        "📅 Bugungi vazifani olish uchun /today ni bosing."
    )


# 🟢 /today komandasi
@dp.message(Command("today"))
async def cmd_today(msg: types.Message):
    day = await get_user(msg.from_user.id)
    if day is None:
        await add_user(msg.from_user.id)
        day = 1
    task = DAY_TASKS.get(day, "✅ Dastur tugadi! 30 kunni yakunlading.")
    kb = types.InlineKeyboardMarkup(inline_keyboard=[
        [types.InlineKeyboardButton(text="✅ Bajarildi", callback_data="done")],
        [types.InlineKeyboardButton(text="🔁 Qayta boshlash", callback_data="reset")]
    ])
    await msg.answer(f"📅 {day}-kun vazifasi:\n\n{task}", reply_markup=kb)


# 🟢 “✅ Bajarildi” tugmasi uchun callback
@dp.callback_query(lambda c: c.data == "done")
async def cb_done(c: types.CallbackQuery):
    day = await get_user(c.from_user.id)
    next_day = min((day or 1) + 1, 30)
    await set_user_day(c.from_user.id, next_day)
    await c.message.edit_text(
        f"✅ {day}-kun bajarildi!\n"
        f"🔥 Ertaga {next_day}-kun vazifasi yuboriladi.\n"
        "Davom eting — siz ajoyib natijaga yaqinlashayapsiz!"
    )
    await c.answer()


# 🟢 “🔁 Qayta boshlash” tugmasi uchun callback
@dp.callback_query(lambda c: c.data == "reset")
async def cb_reset(c: types.CallbackQuery):
    await set_user_day(c.from_user.id, 1)
    await c.message.edit_text(
        "🔁 Dastur qayta boshlandi.\n"
        "Boshlanishga tayyormisiz?\n\n"
        "📅 1-kun vazifasini olish uchun /today ni bosing."
    )
    await c.answer()

import asyncio

if __name__ == "__main__":
    from database import init_db

    async def main():
        await init_db()
        print("🤖 Bot ishga tushyapti... Telegram’da /start yozib ko‘r 👇")
        await dp.start_polling(bot)

    asyncio.run(main())
