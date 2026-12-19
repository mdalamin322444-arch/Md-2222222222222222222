"""একাধিক অ্যাডমিন: মূল অ্যাডমিন (ADMIN_ID) বটের মেনু/কমান্ড থেকেই যে কাউকে অ্যাডমিন করতে বা সরাতে পারেন।

- মূল অ্যাডমিনকে কখনো সরানো যায় না; শুধু তিনিই নতুন অ্যাডমিন যোগ/বাদ করতে পারেন।
- যোগ করা অ্যাডমিনরা বাকি সব অ্যাডমিন-কাজ (সেটিংস, অর্ডার/পেমেন্ট যাচাই, পোস্ট ইত্যাদি) করতে পারেন।
- তালিকা ডাটাবেসের bot_admins টেবিলে থাকে; ADMIN_IDS একটি লাইভ সেট, যা সব মডিউল পড়ে।
"""
import logging
import time

from aiogram import F, Router
from aiogram.filters import Command, CommandObject
from aiogram.types import Message

from config import config
from db import db

router = Router()
OWNER = F.from_user.id == config.admin_id
ADMIN_IDS: set = {config.admin_id}

db.execute("CREATE TABLE IF NOT EXISTS bot_admins(user_id INTEGER PRIMARY KEY, added_by INTEGER, created REAL)")
for _row in db.execute("SELECT user_id FROM bot_admins").fetchall():
    ADMIN_IDS.add(int(_row[0]))


def extra_admins() -> list:
    return sorted(i for i in ADMIN_IDS if i != config.admin_id)


def add_admin(user_id: int, by: int) -> bool:
    if user_id in ADMIN_IDS:
        return False
    db.execute("INSERT OR IGNORE INTO bot_admins(user_id,added_by,created) VALUES(?,?,?)", (user_id, by, time.time()))
    ADMIN_IDS.add(user_id)
    return True


def remove_admin(user_id: int) -> bool:
    if user_id == config.admin_id or user_id not in ADMIN_IDS:
        return False
    db.execute("DELETE FROM bot_admins WHERE user_id=?", (user_id,))
    ADMIN_IDS.discard(user_id)
    return True


def _parse_id(command: CommandObject):
    text = (command.args or "").strip().split()
    if len(text) != 1 or not text[0].lstrip("-").isdigit():
        return None
    value = int(text[0])
    return value if value > 0 else None


@router.message(Command("admin_add"), F.chat.type == "private", OWNER)
async def admin_add(message: Message, command: CommandObject, bot):
    uid = _parse_id(command)
    if uid is None:
        return await message.answer("নতুন অ্যাডমিনের Telegram ইউজার আইডি (শুধু সংখ্যা) লিখুন, যেমন: /admin_add 123456789\n"
                                    "আইডি জানতে তাঁকে বটে /myid লিখতে বলুন।")
    if not add_admin(uid, message.from_user.id):
        return await message.answer("এই আইডি আগে থেকেই অ্যাডমিন।")
    from commands import apply_admin_scope
    await apply_admin_scope(bot, uid)
    await message.answer(f"✅ {uid} এখন অ্যাডমিন। তাঁকে বটে /panel লিখতে বলুন।")
    try:
        await bot.send_message(uid, "👑 আপনাকে এই বটের অ্যাডমিন করা হয়েছে। মেনু খুলতে /panel বা /settings লিখুন।")
    except Exception:
        logging.info("নতুন অ্যাডমিনকে মেসেজ পাঠানো যায়নি (তিনি আগে বটে /start দেননি): %s", uid)
        await message.answer("(তিনি এখনো বটে /start দেননি, তাই তাঁকে মেসেজ যায়নি। /start দিতে বলুন।)")


@router.message(Command("admin_remove"), F.chat.type == "private", OWNER)
async def admin_remove(message: Message, command: CommandObject, bot):
    uid = _parse_id(command)
    if uid is None:
        return await message.answer("যাঁকে সরাবেন তাঁর আইডি লিখুন, যেমন: /admin_remove 123456789")
    if uid == config.admin_id:
        return await message.answer("মূল অ্যাডমিনকে সরানো যায় না।")
    if not remove_admin(uid):
        return await message.answer("এই আইডি অ্যাডমিন তালিকায় নেই।")
    from commands import clear_admin_scope
    await clear_admin_scope(bot, uid)
    await message.answer(f"✅ {uid} আর অ্যাডমিন নন।")


@router.message(Command("admin_list"), F.chat.type == "private", OWNER)
async def admin_list(message: Message):
    others = extra_admins()
    lines = [f"👑 মূল অ্যাডমিন: {config.admin_id}"] + [f"• {i}" for i in others]
    if not others:
        lines.append("আর কোনো অ্যাডমিন নেই। যোগ করতে: /admin_add আইডি")
    await message.answer("\n".join(lines))
