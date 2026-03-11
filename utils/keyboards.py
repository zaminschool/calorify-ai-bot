from aiogram.types import ReplyKeyboardMarkup, KeyboardButton, InlineKeyboardMarkup, InlineKeyboardButton
from utils.texts import LEXICON


def get_lang_kb():
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text="🇺🇿 O'zbek"), KeyboardButton(text="🇷🇺 Русский"), KeyboardButton(text="🇺🇸 English")]
    ], resize_keyboard=True)


def get_main_kb(lang):
    t = LEXICON.get(lang, LEXICON["🇺🇸 English"])
    return ReplyKeyboardMarkup(keyboard=[
        [KeyboardButton(text=t["analyze"]), KeyboardButton(text=t["manual"])],
        [KeyboardButton(text=t["stats"]), KeyboardButton(text=t["workout"])]
    ], resize_keyboard=True)


def get_edit_kb(lang):
    txt = "✏️ Tahrirlash" if "O'zbek" in lang else "✏️ Изменить" if "Русский" in lang else "✏️ Edit"
    return InlineKeyboardMarkup(inline_keyboard=[[InlineKeyboardButton(text=txt, callback_data="edit_cal")]])


from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton
from utils.texts import LEXICON


def get_lang_kb():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇺🇿 O'zbek", callback_data="lang_uz"),
            InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"),
            InlineKeyboardButton(text="🇺🇸 English", callback_data="lang_en")
        ]
    ])


def get_gender_kb(lang_key):
    texts = {
        "lang_uz": ["Erkak 👨", "Ayol 👩"],
        "lang_ru": ["Мужчина 👨", "Женщина 👩"],
        "lang_en": ["Male 👨", "Female 👩"]
    }
    b = texts.get(lang_key, texts["lang_en"])
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=b[0], callback_data="gender_male"),
            InlineKeyboardButton(text=b[1], callback_data="gender_female")
        ]
    ])


def get_main_kb(lang_key):
    t = LEXICON.get(lang_key, LEXICON["lang_en"])
    support_txt = "👤 Support" if "uz" in lang_key else "👤 Поддержка" if "ru" in lang_key else "👤 Support"
    premium_txt = "💎 Premium" if "uz" in lang_key else "💎 Премиум" if "ru" in lang_key else "💎 Premium"
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text=t["analyze"], callback_data="menu_analyze"),
            InlineKeyboardButton(text=support_txt, url="https://t.me/Mirazim_MMM")
        ],
        [
            InlineKeyboardButton(text=t["stats"], callback_data="menu_stats"),
            InlineKeyboardButton(text=t["workout"], callback_data="menu_workout")
        ],
        [
            InlineKeyboardButton(text=premium_txt, callback_data="menu_premium")
        ]
    ])


def get_back_kb(lang_key, callback_data="back_to_main"):
    """
    Dinamik orqaga qaytish tugmasi.
    callback_data orqali qaysi handlerga borishni boshqarish mumkin.
    """
    back_txt = "⬅️ Orqaga" if "uz" in lang_key else "⬅️ Назад" if "ru" in lang_key else "⬅️ Back"
    return InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(text=back_txt, callback_data=callback_data)]
    ])