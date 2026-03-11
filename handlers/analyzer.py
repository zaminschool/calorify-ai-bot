from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from utils.ai_engine import analyze_food_ai
from utils.keyboards import get_back_kb, get_main_kb
from utils.texts import LEXICON
from database import db
import os

router = Router()


class FoodInput(StatesGroup):
    waiting = State()


@router.callback_query(F.data == "menu_analyze")
async def start_analyze(callback: types.CallbackQuery, state: FSMContext):
    user_stats = db.get_stats(callback.from_user.id)
    lang = user_stats["lang"] if user_stats else "lang_en"

    txt = "📸 Ovqat rasmini yuboring yoki nomini yozing:" if "uz" in lang else "📸 Send food photo or name:" if "en" in lang else "📸 Отправьте фото или название еды:"
    await callback.message.answer(txt)
    await callback.answer()
    await state.set_state(FoodInput.waiting)


@router.message(FoodInput.waiting)
async def handle_food(message: types.Message, state: FSMContext):
    user_id = message.from_user.id
    user_stats = db.get_stats(user_id)

    if not user_stats:
        return await message.answer("Avval ro'yxatdan o'ting: /start")

    lang = user_stats["lang"]

    # Tanlangan til bo'yicha lug'atni olamiz
    L = LEXICON.get(lang, LEXICON["lang_uz"])

    msg = await message.answer(L["waiting"])

    res = None
    if message.photo:
        if not os.path.exists("Foods"):
            os.makedirs("Foods")
        path = f"Foods/{user_id}.jpg"
        await message.bot.download(message.photo[-1], destination=path)
        res = await analyze_food_ai(image_path=path, lang=lang)
        if os.path.exists(path):
            os.remove(path)
    elif message.text:
        res = await analyze_food_ai(text_input=message.text, lang=lang)

    if res:
        # 1. Kaloriyani xavfsiz ajratib olish
        try:
            calories_now = int(res.get('cal', 0))
        except:
            calories_now = 0

        # Streakni birinchi yangilaymiz
        db.update_streak(user_id)

        # 2. Bazaga yangi kaloriyani qo'shish
        db.add_consumed_calories(user_id, calories_now)

        # 3. Yangilangan statistikani olish
        stats = db.get_stats(user_id)
        daily_limit = stats["daily_cal"]
        total_consumed = stats["consumed"]
        remaining = max(0, daily_limit - total_consumed)

        # 4. Natija matni (LEXICON orqali tarjima qilingan holatda)
        unknown_txt = L["unknown"]

        text = (
            f"🍴 *{L['food']}:* {res.get('name', unknown_txt)}\n"
            f"⚖️ *{L['portion']}:* {res.get('portion', unknown_txt)}\n"
            f"🔥 *{L['energy']}:* {calories_now} kkal\n"
            f"🥩 {L['protein']}: {res.get('protein', 0)}g\n"
            f"🛢 {L['fat']}: {res.get('fat', 0)}g\n"
            f"🍞 {L['carbs']}: {res.get('carbs', 0)}g\n\n"
            f"💡 *{L['advice']}:* {res.get('advice', '')}\n\n"
            f"📊 *{L['status_today']}:*\n"
            f"✅ {L['total_consumed']}: {total_consumed} kkal\n"
            f"🏁 {L['remaining']}: {remaining} kkal"
        )

        await msg.edit_text(
            text,
            reply_markup=get_back_kb(lang, callback_data="back_after_analysis"),
            parse_mode="Markdown"
        )
    else:
        await msg.edit_text("❌ Xatolik yuz berdi.")

    await state.clear()


@router.callback_query(F.data == "back_after_analysis")
async def back_from_analyzer(callback: types.CallbackQuery, state: FSMContext):
    await state.clear()
    stats = db.get_stats(callback.from_user.id)
    if not stats:
        return

    lang = stats["lang"]
    daily_limit = stats["daily_cal"]
    consumed = stats["consumed"]
    remaining = max(0, daily_limit - consumed)

    L = LEXICON.get(lang, LEXICON["lang_uz"])

    # Menyuning qaytish matni ham LEXICON dan olindi
    status_text = (
        f"🏠 *{L['main_menu']}*\n\n"
        f"📊 Bugun: {consumed}/{daily_limit} kkal\n"
        f"💡 {L['remaining']}: {remaining} kkal"
    )

    # Eski xabarning faqat tugmasini yashirish
    await callback.message.edit_reply_markup(reply_markup=None)

    # Yangi menyuni pastdan chiqarish
    await callback.message.answer(
        text=status_text,
        reply_markup=get_main_kb(lang),
        parse_mode="Markdown"
    )
    await callback.answer()


@router.callback_query(F.data == "menu_premium")
async def premium_info(callback: types.CallbackQuery):
    stats = db.get_stats(callback.from_user.id)
    user_lang = stats["lang"] if stats else "lang_uz"

    premium_messages = {
        "lang_uz": "💎 Premium xizmati tez kunda ishga tushadi!",
        "lang_ru": "💎 Премиум-сервис скоро будет доступен!",
        "lang_en": "💎 Premium service will be available soon!"
    }

    await callback.answer(premium_messages.get(user_lang, premium_messages["lang_uz"]), show_alert=True)