# from aiogram import Router, F, types
# from database import db
# from utils.texts import LEXICON
#
# router = Router()
#
#
# @router.message(F.text.in_([LEXICON[l]["stats"] for l in LEXICON]))
# async def show_stats(message: types.Message):
#     user = db.get_user(message.from_user.id)
#     if not user:
#         return
#
#     lang = user[1]
#     t = LEXICON[lang]
#
#     current_w = user[3]
#     target_w = user[4]
#     streak = user[6]
#     weight_diff = abs(current_w - target_w)
#     estimated_weeks = weight_diff  # Har kg uchun 1 hafta
#
#     text = (
#         f"{t['stats_header']}\n"
#         f"────────────────────\n"
#         f"🔥 **Streak:** {streak + 1} kun\n"
#         f"{t['current_weight']}: {current_w} kg\n"
#         f"{t['target_weight_text']}: {target_w} kg\n"
#         f"{t['diff_weight']}: {weight_diff} kg\n"
#         f"{t['est_time']}: {estimated_weeks} {t['weeks']}\n"
#         f"────────────────────\n"
#         f"{t['keep_going']}"
#     )
#     await message.answer(text, parse_mode="Markdown")
#
#
# @router.message(F.text.in_([LEXICON[l]["workout"] for l in LEXICON]))
# async def show_workout(message: types.Message):
#     user = db.get_user(message.from_user.id)
#     if not user:
#         return
#
#     lang = user[1]
#     current_w = user[3]
#     target_w = user[4]
#
#     # Ozish yoki semirishga qarab mashq tanlash
#     if target_w < current_w:
#         workout_text = LEXICON[lang]["workout_loss"]
#     else:
#         workout_text = LEXICON[lang]["workout_gain"]
#
#     await message.answer(workout_text, parse_mode="Markdown")


from aiogram import Router, F, types
from database import db
from utils.keyboards import get_back_kb
from utils.texts import LEXICON

router = Router()

@router.callback_query(F.data == "menu_stats")
async def show_stats(callback: types.CallbackQuery):
    user = db.get_user(callback.from_user.id)
    if not user: return

    lang = user[1]
    t = LEXICON[lang]
    current_w, target_w, streak = user[3], user[4], user[6]
    weight_diff = abs(current_w - target_w)

    text = (
        f"{t['stats_header']}\n"
        f"────────────────────\n"
        f"🔥 **Streak:** {streak + 1} {t['count']}\n"
        f"{t['current_weight']}: {current_w} kg\n"
        f"{t['target_weight_text']}: {target_w} kg\n"
        f"{t['diff_weight']}: {weight_diff} kg\n"
        f"────────────────────\n"
        f"{t['keep_going']}"
    )
    # Yangi xabar emas, mavjudini tahrirlaymiz va "Orqaga" tugmasini chiqaramiz
    await callback.message.edit_text(text, reply_markup=get_back_kb(lang), parse_mode="Markdown")
    await callback.answer()

@router.callback_query(F.data == "menu_workout")
async def show_workout(callback: types.CallbackQuery):
    user = db.get_user(callback.from_user.id)
    if not user: return

    lang = user[1]
    workout_text = LEXICON[lang]["workout_loss"] if user[4] < user[3] else LEXICON[lang]["workout_gain"]

    # Xabarni tahrirlaymiz
    await callback.message.edit_text(workout_text, reply_markup=get_back_kb(lang), parse_mode="Markdown")
    await callback.answer()