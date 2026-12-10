import os
import json

_SETTINGS_FILE = os.path.join(os.path.dirname(os.path.abspath(__file__)), "user_settings.json")


def _load_settings() -> dict:
    try:
        if os.path.exists(_SETTINGS_FILE):
            with open(_SETTINGS_FILE, "r", encoding="utf-8") as f:
                raw = json.load(f)
                return {int(k): v for k, v in raw.items() if isinstance(v, dict)}
    except Exception:
        pass
    return {}


def _save_settings(data: dict) -> None:
    try:
        serializable = {str(k): v for k, v in data.items()}
        with open(_SETTINGS_FILE, "w", encoding="utf-8") as f:
            json.dump(serializable, f, ensure_ascii=False, indent=2)
    except Exception:
        pass


# Foydalanuvchi sozlamalari (doimiy JSON xotira)
user_settings = _load_settings()


def get_user_lang(user_id: int) -> str:
    return user_settings.get(user_id, {}).get("lang", "uz")


def get_user_age(user_id: int) -> str:
    return str(user_settings.get(user_id, {}).get("age", ""))


def get_user_age_num(user_id: int):
    raw = str(user_settings.get(user_id, {}).get("age", "")).strip()
    if raw.isdigit():
        val = int(raw)
        if 5 <= val <= 16:
            return val
    return None


def get_user_gender(user_id: int) -> str:
    return str(user_settings.get(user_id, {}).get("gender", "")).strip().lower()


def set_user_setting(user_id: int, key: str, value: str) -> None:
    if user_id not in user_settings:
        user_settings[user_id] = {"lang": "uz", "age": "", "gender": ""}
    user_settings[user_id][key] = value
    _save_settings(user_settings)

TEXTS = {
    "uz": {
        "welcome": (
            "Assalomu alaykum, <b>{name}</b>! 🌟\n\n"
            "Men <b>Kichik Alloma AI</b> bo'laman — 7–11 yoshli bolalar uchun <b>8 Sayyorali Rivojlanish Ekotizimi</b>ning aqlli do'sti! 🚀🪐\n\n"
            "🪐 <b>8 Ta Sayyora Ekotizimi:</b>\n"
            "• 🌍 <b>Yer:</b> Kognitiv ta'lim va AI Tutor\n"
            "• 🟠 <b>Yupiter:</b> Rejalashtirish va intizom\n"
            "• 🟡 <b>Venera:</b> Gold Coin virtual do'koni\n"
            "• 🪐 <b>Saturn:</b> Matematika va mantiq\n"
            "• 🟣 <b>Merkuriy:</b> Ijodkorlik va kasblar\n"
            "• 🔵 <b>Uran:</b> Ingliz tili va lug'at\n"
            "• 🔴 <b>Mars:</b> Sport va jismoniy faollik\n"
            "• 🌊 <b>Neptun:</b> Emotsional ong va mehr\n\n"
            "👨‍💻 <b>Asoschi:</b> Shoxrux Komiljonov | 🌐 <a href='https://kichikalloma.uz'>kichikalloma.uz</a>\n"
            "Pastdagi tugmalardan foydalaning yoki savolingizni yozing / ovozli yuboring! 👇"
        ),
        "btn_chat": "🎙️ Kichikalloma Suhbat (Mini App)",
        "btn_translate": "🌐 Tarjimon (Google Translate)",
        "btn_math": "🔢 Matematika Olami",
        "btn_english": "🇬🇧 Ingliz Tili",
        "btn_planets": "🪐 8 ta Sayyora",
        "btn_settings": "⚙️ Sozlamalar",
        "btn_help": "🆘 Yordam (/help)",
        "btn_close": "🔙 Yopish",
        "btn_back": "🔙 Orqaga",
        "btn_all_planets": "🪐 Barcha sayyoralar",
        "back_to_main_msg": "🏠 <b>Asosiy menyudasiz!</b> Savol berishingiz yoki darslarni davom ettirishingiz mumkin 😊",
        "input_placeholder": "Savol yozing yoki bo'limni tanlang...",
        "lang_changed_msg": (
            "🇺🇿 <b>O'zbek tili muvaffaqiyatli tanlandi!</b>\n\n"
            "Barcha bo'limlar, darslar va ovozli javoblar o'zbek tiliga o'tkazildi! 🌟"
        ),
        "help_intro": (
            "✍️ <b>Muammo yoki savolingizni pastga yozing:</b>\n\n"
            "Pastdagi matn yozish joyiga xabaringizni yozib, <b>yuborish (jo'natish)</b> tugmasini bosing.\n\n"
            "Xabaringiz yuborilgach, adminimiz 24 soat ichida sizga javob yozadi.\n"
            "<i>(Bekor qilish uchun pastdagi '❌ Bekor qilish' tugmasini bosing)</i>"
        ),
        "help_sent": (
            "✅ <b>Xabaringiz qabul qilindi!</b>\n\n"
            "Sizga <b>24 soatning ichida admin javob yozadi</b>! ✨"
        ),
        "settings_title": (
            "⚙️ <b>Sozlamalar bo'limi:</b>\n\n"
            "Til, <b>yoshingiz (7–11)</b> va <b>jinsingizni</b> tanlang — AI javoblari hamda ovozi shunga moslashadi! 🎙️✨"
        ),
        "cancel": "❌ Bekor qilish"
    },
    "ru": {
        "welcome": (
            "Привет, <b>{name}</b>! 🌟\n\n"
            "Я <b>Kichikalloma Ai</b> — умный и добрый друг для детей 7–11 лет и их родителей! 🤖✨\n\n"
            "📚 <b>Чему я обучаю:</b>\n"
            "• 🪐 <b>8 планет:</b> Солнечная система и тайны космоса\n"
            "• 🇬🇧 <b>Английский язык:</b> Разговорная речь, словарный запас и произношение\n"
            "• 🔢 <b>Математика:</b> Веселый счет, логика и быстрое умножение\n"
            "• 🌸 <b>Воспитание:</b> Вежливость, этикет и доброта\n"
            "• 🗣️ <b>Голосовое общение:</b> Развитие речи и мышления ребенка\n\n"
            "👨‍💻 <b>Основатель:</b> Шохрух Комилджонов и его команда\n"
            "🌐 <b>Сайт:</b> <a href='https://kichikalloma.uz'>kichikalloma.uz</a>\n\n"
            "Выберите раздел внизу или задайте вопрос голосом / текстом! 👇"
        ),
        "btn_chat": "🎙️ Детский Чат (Mini App)",
        "btn_translate": "🌐 Переводчик (Google Translate)",
        "btn_math": "🔢 Мир Математики",
        "btn_english": "🇬🇧 Английский Язык",
        "btn_planets": "🪐 8 Планет",
        "btn_settings": "⚙️ Настройки",
        "btn_help": "🆘 Помощь (/help)",
        "btn_close": "🔙 Закрыть",
        "btn_back": "🔙 Назад",
        "btn_all_planets": "🪐 Все планеты",
        "back_to_main_msg": "🏠 <b>Вы в главном меню!</b> Задайте вопрос или выберите нужный раздел 😊",
        "input_placeholder": "Задайте вопрос или выберите раздел...",
        "lang_changed_msg": (
            "🇷🇺 <b>Русский язык успешно выбран!</b>\n\n"
            "Все кнопки, уроки и голосовые ответы теперь на русском языке! 🌟"
        ),
        "help_intro": (
            "✍️ <b>Напишите ваш вопрос или проблему внизу:</b>\n\n"
            "Введите текст в поле ввода внизу и нажмите <b>Отправить</b>.\n\n"
            "Администратор ответит вам в течение 24 часов.\n"
            "<i>(Для отмены нажмите '❌ Отмена' внизу)</i>"
        ),
        "help_sent": (
            "✅ <b>Ваше сообщение принято!</b>\n\n"
            "Администратор <b>ответит вам в течение 24 часов</b>! ✨"
        ),
        "settings_title": (
            "⚙️ <b>Настройки профиля:</b>\n\n"
            "Выберите <b>язык</b>, <b>возраст (7–11)</b> и <b>пол</b> — голос и объяснения AI подстроятся под вас! 🎙️✨"
        ),
        "cancel": "❌ Отмена"
    },
    "en": {
        "welcome": (
            "Hello, <b>{name}</b>! 🌟\n\n"
            "I am <b>Kichikalloma Ai</b> — a smart, friendly AI companion for kids aged 7 to 11 and their parents! 🤖✨\n\n"
            "📚 <b>What I teach:</b>\n"
            "• 🪐 <b>8 Planets:</b> The Solar System and mysteries of space\n"
            "• 🇬🇧 <b>English Language:</b> Daily speaking, vocabulary, and pronunciation\n"
            "• 🔢 <b>Mathematics:</b> Fun counting, mental math, and logic\n"
            "• 🌸 <b>Etiquette & Values:</b> Kindness, manners, and discipline\n"
            "• 🗣️ <b>Voice Chat:</b> Speaking and critical thinking skills\n\n"
            "👨‍💻 <b>Founder:</b> Shoxrux Komiljonov and his team\n"
            "🌐 <b>Website:</b> <a href='https://kichikalloma.uz'>kichikalloma.uz</a>\n\n"
            "Choose an option below or ask any question by voice or text! 👇"
        ),
        "btn_chat": "🎙️ Kids Chat (Mini App)",
        "btn_translate": "🌐 Translator (Google Translate)",
        "btn_math": "🔢 World of Math",
        "btn_english": "🇬🇧 English Language",
        "btn_planets": "🪐 8 Planets",
        "btn_settings": "⚙️ Settings",
        "btn_help": "🆘 Help (/help)",
        "btn_close": "🔙 Close",
        "btn_back": "🔙 Back",
        "btn_all_planets": "🪐 All Planets",
        "back_to_main_msg": "🏠 <b>You are in the main menu!</b> Ask a question or choose an activity 😊",
        "input_placeholder": "Ask a question or select a topic...",
        "lang_changed_msg": (
            "🇬🇧 <b>English language successfully selected!</b>\n\n"
            "All menu buttons, lessons, and voice responses are now in English! 🌟"
        ),
        "help_intro": (
            "✍️ <b>Type your message or question below:</b>\n\n"
            "Type into the message input field and press <b>Send</b>.\n\n"
            "Our admin will reply to you within 24 hours.\n"
            "<i>(To cancel, tap '❌ Cancel' below)</i>"
        ),
        "help_sent": (
            "✅ <b>Your message has been received!</b>\n\n"
            "Our admin <b>will reply to you within 24 hours</b>! ✨"
        ),
        "settings_title": (
            "⚙️ <b>Profile Settings:</b>\n\n"
            "Choose your <b>language</b>, <b>age (7–11)</b>, and <b>gender</b> — the AI voice and tone will adapt! 🎙️✨"
        ),
        "cancel": "❌ Cancel"
    }
}
