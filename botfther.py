import logging
import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.exceptions import TelegramAPIError

# إعداد تسجيل الأخطاء لمراقبة أداء البوت
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# --- إعدادات البوت الحقيقية ---
BOT_TOKEN = '8835285315:AAGMgwNFrZJktX_oS7ZQ_Rk7s9wkBA_QreU'
GROUP_USERNAME = '@ygfoote'  # تأكد من وجود الـ @ هنا

# إنشاء كائن البوت والـ Dispatcher الأساسي المعالج للضغط
bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

# دالة فحص العضوية (سريعة جداً ولا تسبب أي تجميد)
async def check_user_in_group(user_id: int) -> bool:
    try:
        member = await bot.get_chat_member(chat_id=GROUP_USERNAME, user_id=user_id)
        # إذا كان العضو موجوداً ورتبته ليست "left" أو "kicked"
        if member.status in ['member', 'administrator', 'creator']:
            return True
        return False
    except TelegramAPIError as e:
        logger.error(f"خطأ أثناء فحص العضو {user_id}: {e}")
        return False

# --- معالج أمر /start ---
@dp.message(Command("start"))
async def start_handler(message: types.Message):
    if message.chat.type == "private":
        is_member = await check_user_in_group(message.from_user.id)
        
        if not is_member:
            text_not_member = (
                "عذراً يجب ان تدخل الى المجموعة اولا:\n"
                "https://t.me/ygfoote"
            )
            await message.answer(text_not_member, disable_web_page_preview=True)
        else:
            await message.answer("تم التفعيل بنجاح ✅")

# --- معالج أمر /help ---
@dp.message(Command("help"))
async def help_handler(message: types.Message):
    if message.chat.type == "private":
        if await check_user_in_group(message.from_user.id):
            await message.answer("🛠️ أرسل البيانات ليتم معالجتها.")
        else:
            await message.answer("عذراً يجب ان تدخل الى المجموعة اولا:\nhttps://t.me/ygfoote", disable_web_page_preview=True)

# --- معالج أمر /about ---
@dp.message(Command("about"))
async def about_handler(message: types.Message):
    if message.chat.type == "private" and await check_user_in_group(message.from_user.id):
        await message.answer("ℹ️ بوت التحقق من الاشتراك الإجباري.")

# تشغيل البوت بنظام النبض المستمر (Polling) ضد التجميد
async def main():
    print("🛡️ بوت Aiogram شغال الآن بنظام الحماية القصوى وضد التجميد...")
    # حذف أي رسائل قديمة تراكمت أثناء إغلاق البوت لبدء صفحة نظيفة
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)

if __name__ == '__main__':
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        logger.info("تم إيقاف البوت.")