"""বটের কমান্ড-তালিকা (Telegram-এর / মেনু)। ভাষা বদলালে i18n স্বয়ংক্রিয়ভাবে বিবরণ অনুবাদ করে।"""
import logging

from aiogram.types import BotCommand, BotCommandScopeChat

from admins import ADMIN_IDS
from config import config

USER_COMMANDS = (
    ("start", "Max / মেনু"), ("max", "Max Shop"), ("contact", "WhatsApp যোগাযোগ"), ("shop_help", "Admin Shop Help"),
    ("search", "কন্টেন্ট খুঁজুন"), ("feedback", "মতামত পাঠান"),
    ("ask", "এআইকে প্রশ্ন"), ("faq", "প্রশ্নোত্তর"), ("rules", "নিয়ম"),
    ("preset_search", "Preset খুঁজুন"), ("txid", "Transaction ID জমা"),
    ("download", "কেনা Preset ডাউনলোড"), ("password", "ZIP পাসওয়ার্ড আবার"), ("support", "Support Ticket"),
    ("referral", "Referral Link"), ("promotions", "Promotion Settings"),
    ("about", "বট সম্পর্কে"), ("myid", "আমার আইডি"), ("lang", "ভাষা / Language"),
)

ADMIN_COMMANDS = (
    ("settings", "⚙️ মেনু সেটিংস (সব কিছু)"), ("aitest", "🧪 এআই পরীক্ষা"), ("admin", "বোতাম মেনু"),
    ("files", "📁 প্রিসেট ফাইল দেখুন/মুছুন"), ("panel", "অ্যাডমিন প্যানেল"),
    ("presets", "সব পণ্য"), ("shop_payments", "অপেক্ষমাণ পেমেন্ট"),
    ("shop_help", "Admin কমান্ড"), ("max", "Max Shop"), ("start", "মেনু"),
)


async def apply(bot) -> None:
    """সাধারণ ও অ্যাডমিন কমান্ড-মেনু বসায় (চালুর সময় এবং ভাষা বদলালে)।"""
    await bot.set_my_commands([BotCommand(command=c, description=d) for c, d in USER_COMMANDS])
    for admin in sorted(ADMIN_IDS):  # মূল ও যোগ করা সব অ্যাডমিনের মেনু
        await apply_admin_scope(bot, admin)


async def apply_admin_scope(bot, user_id: int) -> None:
    try:  # অ্যাডমিনের মেনু: সাধারণ কমান্ডের ওপরে অ্যাডমিন ফাইল
        await bot.set_my_commands(
            [BotCommand(command=c, description=d) for c, d in ADMIN_COMMANDS],
            scope=BotCommandScopeChat(chat_id=user_id))
    except Exception:
        logging.warning("অ্যাডমিন মেনু বসানো যায়নি (%s); আগে বটে /start দিন", user_id)


async def clear_admin_scope(bot, user_id: int) -> None:
    try:
        await bot.delete_my_commands(scope=BotCommandScopeChat(chat_id=user_id))
    except Exception:
        logging.info("অ্যাডমিন মেনু সরানো যায়নি: %s", user_id)
