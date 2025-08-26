import os
import asyncio
from datetime import datetime, timedelta, timezone
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import Message, InlineKeyboardMarkup, InlineKeyboardButton, CallbackQuery, FSInputFile
from yt_dlp import YoutubeDL

# === Автоотключение бота по времени (Москва UTC+3) ===
moscow_time = datetime.now(timezone.utc) + timedelta(hours=3)
if 1 <= moscow_time.hour < 6:
    print("⏰ Бот отключен с 01:00 до 06:00 по Москве.")
    exit()

# 🔐 Токен бота
TOKEN = "7772820876:AAEGz0yX4iPzL4fxkBBeOmwtk0KmRe966e0"

# 📢 Канал для подписки
CHANNEL_USERNAME = "@TokDropX"

bot = Bot(token=TOKEN)
dp = Dispatcher()

# Клавиатура проверки подписки
check_sub_kb = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="✅ Проверить подписку", callback_data="check_sub")],
        [InlineKeyboardButton(text="📢 Подписаться на канал", url=f"https://t.me/{CHANNEL_USERNAME.strip('@')}")]
    ]
)

# === Проверка подписки ===
async def is_subscribed(user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(CHANNEL_USERNAME, user_id)
        return member.status not in ("left", "kicked")
    except Exception:
        return False

# === Старт ===
@dp.message(CommandStart())
async def start_handler(message: Message):
    await message.answer(
        f"👋 Привет, {message.from_user.first_name}!\n\n"
        f"Чтобы пользоваться ботом, нужно подписаться на наш канал {CHANNEL_USERNAME}.",
        reply_markup=check_sub_kb
    )

# === Проверка подписки по кнопке ===
@dp.callback_query(lambda c: c.data == "check_sub")
async def check_subscription(callback: CallbackQuery):
    user_id = callback.from_user.id
    if await is_subscribed(user_id):
        await callback.message.delete()
        await callback.message.answer("✅ Подписка подтверждена!\nТеперь отправьте ссылку на видео для скачивания 🎬")
    else:
        await callback.answer("❌ Вы не подписаны!", show_alert=True)

# === Загрузка видео ===
@dp.message()
async def download_video(message: Message):
    user_id = message.from_user.id
    if not await is_subscribed(user_id):
        await message.answer(
            "❌ Сначала подпишитесь на канал, чтобы пользоваться ботом:",
            reply_markup=check_sub_kb
        )
        return

    url = message.text.strip()
    if not url.startswith(("http://", "https://")):
        await message.answer("⚠️ Отправьте корректную ссылку на видео.")
        return

    await message.answer("⏳ Скачиваю видео, подождите...")

    try:
        ydl_opts = {
            "format": "mp4",
            "outtmpl": "video.mp4",
        }
        with YoutubeDL(ydl_opts) as ydl:
            ydl.download([url])

        video = FSInputFile("video.mp4")
        await bot.send_video(
            chat_id=message.chat.id,
            video=video,
            caption="Вот ваше видео 🎬\nСпасибо, что пользуетесь нашим ботом — @TokDropXBot"
        )

        os.remove("video.mp4")

    except Exception as e:
        await message.answer(f"❌ Ошибка при скачивании видео:\n{e}")

# === Запуск ===
async def main():
    print("✅ Бот запущен и работает...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
