from aiogram import Router, F, types
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from utils.keyboards import get_lang_kb, get_gender_kb, get_main_kb
from utils.texts import LEXICON
from database import db

router = Router()

class Reg(StatesGroup):
    lang = State()
    gender = State()
    age = State()
    h = State()
    w = State()
    tw = State()

@router.message(F.text == "/start")
async def cmd_start(message: types.Message, state: FSMContext):
    await message.answer(
        "✨ Tilni tanlang / Выберите язык / Choose language:",
        reply_markup=get_lang_kb()
    )
    await state.set_state(Reg.lang)

@router.callback_query(F.data == "back_to_main")
async def back_to_main(callback: types.CallbackQuery):
    user = db.get_user(callback.from_user.id)
    lang = user[1] if user else "lang_en"
    main_text = "Asosiy menyu:" if "uz" in lang else "Главное меню:" if "ru" in lang else "Main menu:"
    await callback.message.edit_text(text=main_text, reply_markup=get_main_kb(lang))
    await callback.answer()

@router.callback_query(Reg.lang, F.data.startswith("lang_"))
async def set_lang(callback: types.CallbackQuery, state: FSMContext):
    lang_key = callback.data
    await state.update_data(lang=lang_key)
    prompts = {
        "lang_uz": "Jinsingizni tanlang:",
        "lang_ru": "Выберите ваш пол:",
        "lang_en": "Choose your gender:"
    }
    await callback.message.edit_text(prompts.get(lang_key), reply_markup=get_gender_kb(lang_key))
    await state.set_state(Reg.gender)

@router.callback_query(Reg.gender, F.data.startswith("gender_"))
async def set_gender(callback: types.CallbackQuery, state: FSMContext):
    gender = callback.data.split("_")[1]
    await state.update_data(gender=gender)
    data = await state.get_data()
    lang = data['lang']
    prompts = {
        "lang_uz": "Yoshingizni kiriting:",
        "lang_ru": "Введите ваш возраст:",
        "lang_en": "Enter your age:"
    }
    await callback.message.answer(prompts.get(lang))
    await callback.answer()
    await state.set_state(Reg.age)

@router.message(Reg.age)
async def set_age(message: types.Message, state: FSMContext):
    if not message.text.isdigit():
        return await message.answer("⚠️ Faqat raqam!")
    await state.update_data(age=int(message.text))
    data = await state.get_data()
    await message.answer(LEXICON[data['lang']]["start"])
    await state.set_state(Reg.h)

@router.message(Reg.h)
async def set_h(message: types.Message, state: FSMContext):
    if not message.text.isdigit():
        return await message.answer("⚠️ Faqat raqam!")
    if not int(message.text) >= 100:
        return await message.answer("❗ Bo'yingizni 100 dan baland bo'lishi kerak")
    await state.update_data(h=int(message.text))
    data = await state.get_data()
    await message.answer(LEXICON[data['lang']]["weight"])
    await state.set_state(Reg.w)

@router.message(Reg.w)
async def set_w(message: types.Message, state: FSMContext):
    if not message.text.replace('.', '', 1).isdigit():
        return await message.answer("⚠️ Faqat raqam!")
    await state.update_data(w=float(message.text))
    data = await state.get_data()
    await message.answer(LEXICON[data['lang']]["target"])
    await state.set_state(Reg.tw)

@router.message(Reg.tw)
async def set_tw(message: types.Message, state: FSMContext):
    if not message.text.replace('.', '', 1).isdigit():
        return await message.answer("⚠️ Faqat raqam!")
    tw = float(message.text)
    data = await state.get_data()
    lang, gender, age, h, w = data['lang'], data['gender'], data['age'], data['h'], data['w']

    bmr = (10 * w) + (6.25 * h) - (5 * age)
    cal = int(bmr + 5) if gender == "male" else int(bmr - 161)
    if tw < w: cal -= 500
    elif tw > w: cal += 500

    db.add_user(message.from_user.id, lang, h, w, tw, cal)
    success = {
        "lang_uz": f"✅ Tayyor! Kunlik norma: **{cal} kkal**",
        "lang_ru": f"✅ Готово! Ваша норма: **{cal} ккал**",
        "lang_en": f"✅ Ready! Daily norm: **{cal} kcal**"
    }
    await message.answer(success.get(lang), reply_markup=get_main_kb(lang), parse_mode="Markdown")
    await state.clear()