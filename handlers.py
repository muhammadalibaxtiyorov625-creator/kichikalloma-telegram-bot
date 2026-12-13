import os
import json
import html
import base64
import asyncio
import logging
import aiohttp
from aiogram import Router, F
from aiogram.filters import CommandStart, Command
from aiogram.types import Message, CallbackQuery, FSInputFile, URLInputFile, InputMediaPhoto, BufferedInputFile
from aiogram.enums import ChatAction
from aiogram.fsm.context import FSMContext

from states import SupportState, TranslatorState
from locales import TEXTS, get_user_lang, get_user_age_num, get_user_gender, set_user_setting
from keyboards import (
    get_main_keyboard,
    get_settings_keyboard,
    get_cancel_keyboard,
    get_planets_keyboard,
    get_single_planet_keyboard,
    get_translator_inline_keyboard
)
from planets_service import (
    get_all_planets,
    get_planet_by_id,
    resolve_planet_image,
    get_overview_image
)

logger = logging.getLogger(__name__)
router = Router()

async def _async_send_voice_note(message: Message, text: str, user_id: int, lang: str = None) -> None:
    """Fon rejimida tanlangan til, yosh va jinsga mos tabiiy ovozni yaratib yuborish"""
    try:
        if not lang:
            lang = get_user_lang(user_id)
        child_age = get_user_age_num(user_id)
        child_gender = get_user_gender(user_id)
        from elevenlabs_service import generate_voice
        await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.RECORD_VOICE)
        audio_path = f"ai_voice_{user_id}_{message.message_id}.mp3"
        audio_file = await asyncio.to_thread(generate_voice, text, audio_path, lang, child_age, child_gender)
        if audio_file and os.path.exists(audio_file):
            caption = "🎙️ <i>Kichik Alloma AI ovozi</i>" if lang == "uz" else ("🎙️ <i>Голос Kichik Alloma AI</i>" if lang == "ru" else "🎙️ <i>Kichik Alloma AI Voice</i>")
            await message.answer_voice(
                voice=FSInputFile(audio_file),
                caption=caption,
                parse_mode="HTML"
            )
            try:
                os.remove(audio_file)
            except Exception:
                pass
    except Exception as e:
        logger.warning(f"Async voice generation xatosi: {e}")

# /start komandasi va "🔄 Boshlash (/start)" tugmasi
@router.message(CommandStart())
@router.message(F.text.in_([
    "🔄 Boshlash (/start)",
    "🔄 Старт (/start)",
    "🔄 Start (/start)",
    "Boshlash",
    "/start"
]))
async def command_start_handler(message: Message, state: FSMContext) -> None:
    await state.clear()
    user_id = message.from_user.id
    lang = get_user_lang(user_id)
    t = TEXTS.get(lang, TEXTS["uz"])
    user_name = message.from_user.first_name or "Do'stim"

    welcome_text = t["welcome"].format(name=user_name)
    overview_img = get_overview_image(lang)
    sent_photo = False
    if overview_img:
        try:
            photo = FSInputFile(overview_img) if os.path.exists(overview_img) else URLInputFile(overview_img)
            if len(welcome_text) <= 1024:
                await message.answer_photo(
                    photo=photo,
                    caption=welcome_text,
                    reply_markup=get_main_keyboard(lang),
                    parse_mode="HTML"
                )
                sent_photo = True
            else:
                await message.answer_photo(photo=photo)
        except Exception as e:
            logger.warning(f"Start rasmini yuborishda xato: {e}")

    if not sent_photo:
        await message.answer(
            welcome_text,
            reply_markup=get_main_keyboard(lang),
            parse_mode="HTML"
        )
    voice_greeting = "Assalomu alaykum, do'stim! Kichik Alloma koinotiga xush kelibsiz!" if lang == "uz" else ("Привет, мой юный друг! Добро пожаловать во вселенную Kichik Alloma!" if lang == "ru" else "Hello my friend! Welcome to the Kichik Alloma universe!")
    asyncio.create_task(_async_send_voice_note(message, voice_greeting, user_id, lang=lang))

# /help komandasi va "🆘 Yordam (/help)" tugmasi
@router.message(Command("help"))
@router.message(F.text.in_([
    "🆘 Yordam (/help)",
    "🆘 Помощь (/help)",
    "🆘 Help (/help)",
    "🆘 Yordam / Bog'lanish",
    "ℹ️ Yordam",
    "Yordam",
    "/help"
]))
async def help_button_handler(message: Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    lang = get_user_lang(user_id)
    t = TEXTS.get(lang, TEXTS["uz"])

    await state.set_state(SupportState.waiting_for_help_message)
    await message.answer(
        t["help_intro"],
        reply_markup=get_cancel_keyboard(lang),
        parse_mode="HTML"
    )

# Bekor qilish tugmasi bosilganda
@router.message(SupportState.waiting_for_help_message, F.text.in_(["❌ Bekor qilish", "❌ Отмена", "❌ Cancel"]))
async def cancel_support_handler(message: Message, state: FSMContext) -> None:
    await state.clear()
    user_id = message.from_user.id
    lang = get_user_lang(user_id)
    cancel_msg = "❌ Bekor qilindi. Asosiy menyudasiz." if lang == "uz" else ("❌ Отменено. Вы в главном меню." if lang == "ru" else "❌ Cancelled. You are in the main menu.")
    await message.answer(
        cancel_msg,
        reply_markup=get_main_keyboard(lang)
    )

# Foydalanuvchi yordam so'rab matn yozib jo'natganda
@router.message(SupportState.waiting_for_help_message, F.text)
async def process_support_message(message: Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    user_name = message.from_user.full_name
    username = f"@{message.from_user.username}" if message.from_user.username else f"ID: {user_id}"
    user_text = message.text
    lang = get_user_lang(user_id)
    t = TEXTS.get(lang, TEXTS["uz"])

    logger.info(
        f"\n[YANGI YORDAM XABARI] Foydalanuvchi: {user_name} ({username})\n"
        f"Matn: {user_text}\n"
        f"Admin @v_shoxrux ga yo'naltirilgan.\n"
    )

    await state.clear()
    await message.answer(
        t["help_sent"],
        reply_markup=get_main_keyboard(lang),
        parse_mode="HTML"
    )

# /settings komandasi va Sozlamalar tugmasi
@router.message(Command("settings"))
@router.message(F.text.in_([
    "⚙️ Sozlamalar",
    "⚙️ Настройки",
    "⚙️ Settings",
    "/settings"
]))
async def settings_button_handler(message: Message, state: FSMContext) -> None:
    await state.clear()
    user_id = message.from_user.id
    lang = get_user_lang(user_id)
    t = TEXTS.get(lang, TEXTS["uz"])

    await message.answer(
        t["settings_title"],
        reply_markup=get_settings_keyboard(user_id),
        parse_mode="HTML"
    )

# Tilni o'zgartirish callback — FAQAT TILLAR, DARHOL HAMMA MENYU VA OVOZ SHU TILGA O'TADI!
@router.callback_query(F.data.startswith("set_lang:"))
async def change_lang_callback(callback: CallbackQuery) -> None:
    new_lang = callback.data.split(":")[1]
    user_id = callback.from_user.id
    set_user_setting(user_id, "lang", new_lang)
    
    alert_text = "Til o'zgartirildi: O'ZBEKCHA ✅" if new_lang == "uz" else ("Язык изменен: РУССКИЙ ✅" if new_lang == "ru" else "Language changed: ENGLISH ✅")
    await callback.answer(alert_text)

    t = TEXTS.get(new_lang, TEXTS["uz"])
    try:
        await callback.message.edit_text(
            t["settings_title"],
            reply_markup=get_settings_keyboard(user_id),
            parse_mode="HTML"
        )
    except Exception:
        pass
    
    # Asosiy klaviaturani ham darhol yangi tilga o'tkazish
    await callback.message.answer(
        t["lang_changed_msg"],
        reply_markup=get_main_keyboard(new_lang),
        parse_mode="HTML"
    )
    asyncio.create_task(_async_send_voice_note(callback.message, t["lang_changed_msg"], user_id, lang=new_lang))


# Yoshni o'zgartirish callback (7-11)
@router.callback_query(F.data.startswith("set_age:"))
async def change_age_callback(callback: CallbackQuery) -> None:
    age_val = callback.data.split(":")[1]
    user_id = callback.from_user.id
    lang = get_user_lang(user_id)
    set_user_setting(user_id, "age", age_val)
    msg = f"Yoshingiz tanlandi: {age_val} ✅" if lang == "uz" else (f"Возраст выбран: {age_val} ✅" if lang == "ru" else f"Age selected: {age_val} ✅")
    await callback.answer(msg)
    t = TEXTS.get(lang, TEXTS["uz"])
    try:
        await callback.message.edit_text(
            t["settings_title"],
            reply_markup=get_settings_keyboard(user_id),
            parse_mode="HTML"
        )
    except Exception:
        pass


# Jinsni o'zgartirish callback (O'g'il / Qiz)
@router.callback_query(F.data.startswith("set_gender:"))
async def change_gender_callback(callback: CallbackQuery) -> None:
    gender_val = callback.data.split(":")[1]
    user_id = callback.from_user.id
    lang = get_user_lang(user_id)
    set_user_setting(user_id, "gender", gender_val)
    if lang == "uz":
        label = "O'g'il bola (Sardor ovozi) ✅" if gender_val == "male" else "Qiz bola (Madina ovozi) ✅"
    elif lang == "ru":
        label = "Мальчик ✅" if gender_val == "male" else "Девочка ✅"
    else:
        label = "Boy voice ✅" if gender_val == "male" else "Girl voice ✅"
    await callback.answer(label)
    t = TEXTS.get(lang, TEXTS["uz"])
    try:
        await callback.message.edit_text(
            t["settings_title"],
            reply_markup=get_settings_keyboard(user_id),
            parse_mode="HTML"
        )
    except Exception:
        pass

# Sozlamalarni yopish
@router.callback_query(F.data == "close_settings")
async def close_settings_callback(callback: CallbackQuery) -> None:
    await callback.answer()
    await callback.message.delete()

# Mini App dan qaytgan ma'lumotlar
@router.message(F.web_app_data)
async def webapp_data_handler(message: Message) -> None:
    raw_data = message.web_app_data.data
    try:
        data = json.loads(raw_data)
        stars = data.get("stars", 3)
        score = data.get("score", 100)
        topic = data.get("topic", "Learning Practice")

        congrats_text = (
            f"🎉 <b>Super! Barakalla, {message.from_user.first_name}!</b> 🌟\n\n"
            f"📚 Mavzu: <b>{topic}</b>\n"
            f"⭐ Yulduzchalar: {'⭐' * stars}\n"
            f"🎯 Ball: <b>{score} / 100</b>\n\n"
            f"Mashg'ulotni a'lo bajardingiz! Yana davom ettirish uchun pastdagi tugmalardan foydalaning!"
        )
        await message.answer(congrats_text, parse_mode="HTML")
    except Exception:
        await message.answer("✅ Mashg'ulot natijalari muvaffaqiyatli saqlandi! Barakalla! 🌟")

# /about, /startup komandalari — Asoschi Shoxrux Komiljonov va uning jamoasi
@router.message(Command("startup"))
@router.message(Command("about"))
@router.message(F.text.lower().in_([
    "startup", "start up", "loyiha", "loyihasi", "haqida", "asoschi", "muallif",
    "о проекте", "основатель", "кто создал", "about", "founder"
]))
async def startup_info_handler(message: Message) -> None:
    user_id = message.from_user.id
    lang = get_user_lang(user_id)
    
    if lang == "ru":
        info_text = (
            "🚀 <b>Kichik Alloma — Образовательная экосистема из 8 планет для детей 7–11 лет</b>\n\n"
            "👨‍💻 <b>Основатель (Founder):</b> Шохрух Комилджонов и его талантливая команда\n"
            "🌐 <b>Официальный сайт:</b> <a href='https://kichikalloma.uz'>kichikalloma.uz</a>\n"
            "📖 <b>Статья в Википедии:</b> <a href='https://uz.wikipedia.org/w/index.php?title=Startup&oldid=6268714'>Startup maqolasi</a>\n\n"
            "🪐 <b>8 Планет экосистемы:</b>\n"
            "• 🌍 <b>Земля:</b> AI Tutor и когнитивное развитие\n"
            "• 🟠 <b>Юпитер:</b> Самодисциплина и тайм-менеджмент\n"
            "• 🟡 <b>Венера:</b> Виртуальный магазин за Gold Coins\n"
            "• 🪐 <b>Сатурн:</b> Математика, счет и логические задачи\n"
            "• 🟣 <b>Меркурий:</b> Творчество и профессии будущего\n"
            "• 🔵 <b>Уран:</b> Английский язык и словарный запас\n"
            "• 🔴 <b>Марс:</b> Физическая активность и упражнения\n"
            "• 🌊 <b>Нептун:</b> Эмоциональная грамотность и чувства\n\n"
            "🛡️ <b>Безопасность:</b> Родительский контроль, безопасный лимит AI 20 минут в день!"
        )
    elif lang == "en":
        info_text = (
            "🚀 <b>Kichik Alloma — 8-Planet Educational Ecosystem for Kids 7–11</b>\n\n"
            "👨‍💻 <b>Founder & Lead:</b> Shoxrux Komiljonov and his dedicated team\n"
            "🌐 <b>Official Website:</b> <a href='https://kichikalloma.uz'>kichikalloma.uz</a>\n"
            "📖 <b>Wikipedia:</b> <a href='https://uz.wikipedia.org/w/index.php?title=Startup&oldid=6268714'>Startup Article</a>\n\n"
            "🪐 <b>8 Cosmic Planets:</b>\n"
            "• 🌍 <b>Earth:</b> AI Tutor & Cognitive Education\n"
            "• 🟠 <b>Jupiter:</b> Self-discipline and daily routines\n"
            "• 🟡 <b>Venus:</b> Virtual Gold Coin Store\n"
            "• 🪐 <b>Saturn:</b> Mathematics and Logic puzzles\n"
            "• 🟣 <b>Mercury:</b> Creativity and Future Careers\n"
            "• 🔵 <b>Uranus:</b> English Vocabulary & Pronunciation\n"
            "• 🔴 <b>Mars:</b> Physical fitness and movement\n"
            "• 🌊 <b>Neptune:</b> Emotional intelligence & feelings\n\n"
            "🛡️ <b>Safety:</b> Parent Dashboard, safe 20-min daily limit!"
        )
    else:
        info_text = (
            "🚀 <b>Kichik Alloma — 8 Sayyorali Rivojlanish Ekotizimi</b>\n\n"
            "👨‍💻 <b>Asoschi (Founder & Lead Developer):</b> Shoxrux Komiljonov va uning jamoasi\n"
            "🌐 <b>Rasmiy veb-sayt:</b> <a href='https://kichikalloma.uz'>kichikalloma.uz</a>\n"
            "📖 <b>Vikipediya sahifasi:</b> <a href='https://uz.wikipedia.org/w/index.php?title=Startup&oldid=6268714'>Startup maqolasi</a>\n\n"
            "🪐 <b>8 ta Sayyora Ekotizimi:</b>\n"
            "• 🌍 <b>Yer (Kognitiv ta’lim + AI Tutor):</b> Sokratik usulda ta'lim beruvchi AI\n"
            "• 🟠 <b>Yupiter (O‘z-o‘zini boshqarish):</b> Kunni rejalashtirish va intizom\n"
            "• 🟡 <b>Venera (Virtual Store):</b> Gold Coin evaziga do'kon\n"
            "• 🪐 <b>Saturn (Matematika + mantiq):</b> Tezkor misollar va testlar\n"
            "• 🟣 <b>Merkuriy (Ijodkorlik + kasblar):</b> Ijodiyot va kelajak kasblari\n"
            "• 🔵 <b>Uran (English Vocabulary):</b> Inglizcha so'zlar va to'g'ri talaffuz\n"
            "• 🔴 <b>Mars (Jismoniy faollik):</b> Jismoniy harakat va sport\n"
            "• 🌊 <b>Neptun (Emotsional savodxonlik):</b> Hissiyotlarni tanish va mehr\n\n"
            "🛡️ <b>Xavfsizlik:</b> Parent Dashboard, bolalar xavfsizligi, kunlik 20 daqiqalik xavfsiz limit."
        )

    await message.answer(info_text, reply_markup=get_main_keyboard(lang), parse_mode="HTML")

# 🌐 Google Translate Tarjimon tugmasi va oqimi
async def _run_google_translate_api(text: str, target_lang: str = "auto", child_age: int = None, child_gender: str = ""):
    """AI Antigravity /api/translate orqali Google Translate + haqiqiy til ovozini olish."""
    base_url = os.getenv("AI_ANTIGRAVITY_URL", "http://127.0.0.1:2001").rstrip("/")
    try:
        req_body = {"text": text, "target_lang": target_lang}
        if child_age is not None:
            req_body["child_age"] = int(child_age)
        if child_gender:
            req_body["child_gender"] = child_gender
        timeout = aiohttp.ClientTimeout(total=20.0)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(f"{base_url}/api/translate", json=req_body) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    b64 = data.get("audio_base64") or ""
                    aud_bytes = base64.b64decode(b64.split(",", 1)[1]) if b64.startswith("data:audio") and "," in b64 else None
                    return data, aud_bytes
    except Exception as e:
        logger.debug(f"AI Antigravity translate xato: {e}")

    # Zaxira: to'g'ridan-to'g'ri Google Translate HTTP so'rovi
    try:
        import urllib.parse
        tl = "en" if target_lang == "auto" else target_lang
        url = f"https://translate.googleapis.com/translate_a/single?client=gtx&sl=auto&tl={urllib.parse.quote(tl)}&dt=t&q={urllib.parse.quote(text)}"
        timeout = aiohttp.ClientTimeout(total=8.0)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(url) as resp:
                if resp.status == 200:
                    raw = await resp.json()
                    tr_txt = "".join(item[0] for item in raw[0] if item and item[0])
                    return {"translated": tr_txt, "target_lang": tl, "target_name": tl.upper(), "romanization": ""}, None
    except Exception:
        pass
    return None, None


@router.message(Command("translate"))
@router.message(Command("tarjimon"))
@router.message(F.text.in_([
    "🌐 Tarjimon",
    "🌐 Переводчик",
    "🌐 Translator",
    "🌐 Tarjimon (Google Translate)",
    "🌐 Переводчик (Google Translate)",
    "🌐 Translator (Google Translate)",
    "Tarjimon", "tarjimon", "tarjima"
]))
async def translator_menu_handler(message: Message, state: FSMContext) -> None:
    await state.set_state(TranslatorState.waiting_for_translation)
    await state.update_data(target_lang="auto")
    intro = (
        "🌐 <b>Tarjimon (Kichik Alloma)</b> ✨\n\n"
        "Xohlagan so'z yoki gapingizni <b>yozing</b> yoki <b>ovozli xabar</b> qilib yuboring — "
        "men tarjima qilib, o'sha tilning haqiqiy ovozida o'qib beraman! 🎙️\n\n"
        "Masalan:\n"
        "• <i>what</i> → <i>nima</i>\n"
        "• <i>salom do'stim</i> → <i>Hello my friend</i>\n"
        "• Yoki quyidan kerakli tilni tanlang 👇"
    )
    await message.answer(intro, reply_markup=get_translator_inline_keyboard("auto"), parse_mode="HTML")


@router.callback_query(F.data.startswith("tr_lang:"))
async def translator_lang_callback(callback: CallbackQuery, state: FSMContext) -> None:
    target = callback.data.split(":")[1]
    await state.set_state(TranslatorState.waiting_for_translation)
    await state.update_data(target_lang=target)
    await callback.answer(f"Til tanlandi: {target.upper()} ✅")
    try:
        await callback.message.edit_reply_markup(reply_markup=get_translator_inline_keyboard(target))
    except Exception:
        pass


@router.callback_query(F.data == "tr_close")
async def translator_close_callback(callback: CallbackQuery, state: FSMContext) -> None:
    await state.clear()
    user_id = callback.from_user.id
    lang = get_user_lang(user_id)
    await callback.answer("Asosiy menyuga qaytildi")
    try:
        await callback.message.delete()
    except Exception:
        pass
    await callback.message.answer("🏠 <b>Asosiy menyudasiz!</b>", reply_markup=get_main_keyboard(lang), parse_mode="HTML")


@router.message(TranslatorState.waiting_for_translation, F.text)
async def translator_text_handler(message: Message, state: FSMContext) -> None:
    txt = message.text.strip()
    user_id = message.from_user.id
    lang = get_user_lang(user_id)

    # Agar boshqa menyu tugmasi bosilsa tarjimondan chiqish
    if txt in ["🪐 8 ta Sayyora", "🪐 8 Планет", "🪐 8 Planets", "⚙️ Sozlamalar", "⚙️ Настройки", "⚙️ Settings", "🆘 Yordam (/help)", "🆘 Помощь (/help)", "🆘 Help (/help)", "❌ Bekor qilish", "❌ Отмена", "❌ Cancel"]:
        await state.clear()
        if "Sayyora" in txt or "Планет" in txt or "Planets" in txt:
            await planets_menu_handler(message, state)
        elif "Sozlamalar" in txt or "Настройки" in txt or "Settings" in txt:
            await settings_button_handler(message, state)
        elif "Yordam" in txt or "Помощь" in txt or "Help" in txt:
            await help_button_handler(message, state)
        else:
            await message.answer("🏠 Asosiy menyu", reply_markup=get_main_keyboard(lang))
        return

    await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)
    data_state = await state.get_data()
    target_lang = data_state.get("target_lang", "auto")

    # Agar foydalanuvchi tabiiy gap ko'rinishida ("what uzb tilida qanday bo'ladi?") yozgan bo'lsa
    from gemini_ai import ask_ai_with_voice
    child_age = get_user_age_num(user_id)
    child_gender = get_user_gender(user_id)
    if any(k in txt.lower() for k in ["tilida", "qanday bo'ladi", "qanday boladi", "nima degani", "inglizcha nima", "koreyscha nima", "ruscha nima"]):
        reply_txt, aud_bytes = await asyncio.to_thread(ask_ai_with_voice, txt, lang, user_id, child_age, child_gender)
        await message.answer(html.escape(reply_txt), reply_markup=get_translator_inline_keyboard(target_lang), parse_mode="HTML")
        if aud_bytes:
            await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.RECORD_VOICE)
            await message.answer_voice(voice=BufferedInputFile(aud_bytes, filename="translate_voice.mp3"), caption="🎙️ Tarjima ovozi ✨")
        return

    tr_data, aud_bytes = await _run_google_translate_api(txt, target_lang=target_lang, child_age=child_age, child_gender=child_gender)
    if tr_data and tr_data.get("translated"):
        rom = f"\n🗣️ <i>Talaffuz:</i> <code>{html.escape(tr_data['romanization'])}</code>" if tr_data.get("romanization") else ""
        res_msg = (
            f"🌐 <b>Tarjimon</b> ({html.escape(tr_data.get('target_name', tr_data.get('target_lang', '')))})\n\n"
            f"📝 <b>Asl matn:</b> {html.escape(txt)}\n"
            f"✅ <b>Tarjimasi:</b> <b>{html.escape(tr_data['translated'])}</b>{rom}"
        )
        await message.answer(res_msg, reply_markup=get_translator_inline_keyboard(target_lang), parse_mode="HTML")
        if aud_bytes:
            await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.RECORD_VOICE)
            await message.answer_voice(voice=BufferedInputFile(aud_bytes, filename="translate_voice.mp3"), caption="🎙️ Haqiqiy talaffuz ✨")
        else:
            asyncio.create_task(_async_send_voice_note(message, tr_data["translated"], user_id, lang=tr_data.get("target_lang", "en")))
    else:
        await message.answer("Tarjima qilishda xatolik yuz berdi. Qaytadan urinib ko'ring!")


@router.message(TranslatorState.waiting_for_translation, F.voice)
async def translator_voice_handler(message: Message, state: FSMContext) -> None:
    user_id = message.from_user.id
    lang = get_user_lang(user_id)
    local_ogg = f"tr_voice_{user_id}_{message.message_id}.ogg"
    try:
        await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)
        file_info = await message.bot.get_file(message.voice.file_id)
        await message.bot.download_file(file_info.file_path, local_ogg)
        from elevenlabs_service import transcribe_voice
        spoken = await asyncio.to_thread(transcribe_voice, local_ogg, lang)
        if spoken:
            data_state = await state.get_data()
            target_lang = data_state.get("target_lang", "auto")
            tr_data, aud_bytes = await _run_google_translate_api(
                spoken,
                target_lang=target_lang,
                child_age=get_user_age_num(user_id),
                child_gender=get_user_gender(user_id)
            )
            if tr_data and tr_data.get("translated"):
                rom = f"\n🗣️ <i>Talaffuz:</i> <code>{html.escape(tr_data['romanization'])}</code>" if tr_data.get("romanization") else ""
                res_msg = (
                    f"👂 <b>Eshitildi:</b> <i>\"{html.escape(spoken)}\"</i>\n\n"
                    f"🌐 <b>Tarjimon ({html.escape(tr_data.get('target_name', ''))}):</b>\n"
                    f"✅ <b>{html.escape(tr_data['translated'])}</b>{rom}"
                )
                await message.answer(res_msg, reply_markup=get_translator_inline_keyboard(target_lang), parse_mode="HTML")
                if aud_bytes:
                    await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.RECORD_VOICE)
                    await message.answer_voice(voice=BufferedInputFile(aud_bytes, filename="translate_voice.mp3"), caption="🎙️ Haqiqiy talaffuz ✨")
                return
        await message.reply("Ovozingizni aniq eshita olmadim, qaytadan ayting yoki yozib yuboring! 🎙️")
    finally:
        if os.path.exists(local_ogg):
            try:
                os.remove(local_ogg)
            except Exception:
                pass


# (Matematika va Ingliz tili endi to'g'ridan-to'g'ri aqlli AI orqali ishlaydi)

# 🪐 8 ta Sayyora tugmasi va buyruqlari
def get_planets_buttons() -> InlineKeyboardMarkup:
    return get_planets_keyboard("uz")

def _get_planets_overview_text(lang: str = "uz") -> tuple[str, str]:
    if lang == "ru":
        text = (
            "🪐 <b>Kichik Alloma — 8 Удивительных Планет!</b> 🚀✨\n\n"
            "В нашей экосистеме каждая планета — это отдельный мир знаний и развития:\n\n"
            "• 🌍 <b>Земля</b> — Когнитивное развитие (AI Учитель)\n"
            "• ⚽ <b>Марс</b> — Физическая активность и упражнения\n"
            "• 🎙️ <b>Уран</b> — Английский язык и словарный запас\n"
            "• 🛍️ <b>Венера</b> — Золотые монеты и магазин наград\n"
            "• 💖 <b>Нептун</b> — Эмоциональный интеллект и доброта\n"
            "• 🪐 <b>Сатурн</b> — Математика, логика и быстрый счет\n"
            "• 🎨 <b>Меркурий</b> — Профессии будущего и творчество\n"
            "• ⏰ <b>Юпитер</b> — Распорядок дня и тайм-менеджмент\n\n"
            "📸 <b>Выберите планету ниже, чтобы открыть её подробности:</b> 👇"
        )
        voice_text = "Добро пожаловать в космическую систему Kichik Alloma! Выбери любую планету ниже, чтобы открыть её тайны!"
    elif lang == "en":
        text = (
            "🪐 <b>Kichik Alloma — 8 Wonderful Planets!</b> 🚀✨\n\n"
            "In our ecosystem, each planet represents a unique world of knowledge:\n\n"
            "• 🌍 <b>Earth</b> — Cognitive Learning (Socratic AI Tutor)\n"
            "• ⚽ <b>Mars</b> — Physical fitness and workouts\n"
            "• 🎙️ <b>Uranus</b> — English Vocabulary & Pronunciation\n"
            "• 🛍️ <b>Venus</b> — Gold Coins & Virtual Store\n"
            "• 💖 <b>Neptune</b> — Emotional Intelligence & Mindfulness\n"
            "• 🪐 <b>Saturn</b> — Mathematics and Logic puzzles\n"
            "• 🎨 <b>Mercury</b> — Future Careers and Arts\n"
            "• ⏰ <b>Jupiter</b> — Time management & routines\n\n"
            "📸 <b>Select a planet below to view details and facts:</b> 👇"
        )
        voice_text = "Welcome to the Kichik Alloma universe! Pick any planet below to explore its mysteries and pictures!"
    else:
        text = (
            "🪐 <b>Kichik Alloma — 8 ta Moʻjizaviy Sayyora!</b> 🚀✨\n\n"
            "Platformamizda har bir sayyora bolalar uchun alohida rivojlanish va bilim olamidir:\n\n"
            "• 🌍 <b>Yer</b> — Kognitiv ta'lim (AI ustoz bilan darslar)\n"
            "• ⚽ <b>Mars</b> — Jismoniy faollik va mashqlar\n"
            "• 🎙️ <b>Uran</b> — Ingliz tili va yangi so'zlar\n"
            "• 🛍️ <b>Venera</b> — Oltin tangalar va virtual do'kon\n"
            "• 💖 <b>Neptun</b> — Emotsional savodxonlik va his-tuyg'ular\n"
            "• 🪐 <b>Saturn</b> — Matematika va mantiqiy misollar\n"
            "• 🎨 <b>Merkuriy</b> — Kelajak kasblari va ijodiyot\n"
            "• ⏰ <b>Yupiter</b> — Taym-menejment va intizom\n\n"
            "📸 <b>Sayyoraning rasmi va ma'lumotini ko'rish uchun quyidagi tugmalardan birini tanlang:</b> 👇"
        )
        voice_text = "Kichik Alloma koinotiga xush kelibsiz! Sayyoralardan birini tanlang, men uning rasmi va sirlarini ochib beraman!"
    return text, voice_text

@router.message(Command("sayyoralar"))
@router.message(F.text.in_([
    "🪐 8 ta Sayyora", "🪐 8 Планет", "🪐 8 Planets",
    "sayyoralar", "планеты", "planets"
]))
async def planets_menu_handler(message: Message, state: FSMContext) -> None:
    await state.clear()
    user_id = message.from_user.id
    lang = get_user_lang(user_id)
    text, voice_text = _get_planets_overview_text(lang)
    overview_img = get_overview_image(lang)
    markup = get_planets_keyboard(lang)

    sent = False
    if overview_img:
        try:
            photo = FSInputFile(overview_img) if os.path.exists(overview_img) else URLInputFile(overview_img)
            await message.answer_photo(
                photo=photo,
                caption=text,
                reply_markup=markup,
                parse_mode="HTML"
            )
            sent = True
        except Exception as e:
            logger.warning(f"Umumiy sayyoralar rasmini yuborishda xato: {e}")

    if not sent:
        await message.answer(text, reply_markup=markup, parse_mode="HTML")

    asyncio.create_task(_async_send_voice_note(message, voice_text, user_id, lang=lang))

# 8 ta sayyora umumiy menyusiga qaytish callback ("🪐 Barcha sayyoralar")
@router.callback_query(F.data == "planets_menu")
async def planets_menu_callback(callback: CallbackQuery) -> None:
    user_id = callback.from_user.id
    lang = get_user_lang(user_id)
    await callback.answer("🪐 8 ta Sayyora")

    text, _ = _get_planets_overview_text(lang)
    overview_img = get_overview_image(lang)
    markup = get_planets_keyboard(lang)

    done = False
    if overview_img:
        try:
            photo = FSInputFile(overview_img) if os.path.exists(overview_img) else URLInputFile(overview_img)
            if callback.message.photo:
                await callback.message.edit_media(
                    media=InputMediaPhoto(media=photo, caption=text, parse_mode="HTML"),
                    reply_markup=markup
                )
                done = True
            else:
                await callback.message.answer_photo(
                    photo=photo,
                    caption=text,
                    reply_markup=markup,
                    parse_mode="HTML"
                )
                done = True
        except Exception as e:
            logger.warning(f"Sayyoralar menyusiga qaytishda xato: {e}")

    if not done:
        try:
            await callback.message.edit_text(text, reply_markup=markup, parse_mode="HTML")
        except Exception:
            await callback.message.answer(text, reply_markup=markup, parse_mode="HTML")

# Sayyoralar menyusini yopish va asosiy menyuga qaytish callback ("🔙 Orqaga")
@router.callback_query(F.data == "close_planets")
async def close_planets_callback(callback: CallbackQuery) -> None:
    user_id = callback.from_user.id
    lang = get_user_lang(user_id)
    t = TEXTS.get(lang, TEXTS["uz"])
    await callback.answer()

    try:
        await callback.message.delete()
    except Exception:
        pass

    await callback.message.answer(
        t.get("back_to_main_msg", "🏠 <b>Asosiy menyudasiz!</b>"),
        reply_markup=get_main_keyboard(lang),
        parse_mode="HTML"
    )

# Bitta sayyoraning rasmi va ma'lumotini ko'rsatish callback
@router.callback_query(F.data.startswith("planet_view:"))
async def planet_view_callback(callback: CallbackQuery) -> None:
    planet_id = callback.data.split(":")[1]
    user_id = callback.from_user.id
    lang = get_user_lang(user_id)
    p = get_planet_by_id(planet_id, lang=lang)
    if not p:
        await callback.answer("Sayyora topilmadi!", show_alert=True)
        return

    title = p.get("title", "")
    await callback.answer(f"🪐 {title} sayyorasi!")

    desc = p.get("description", "")
    prompt_select = (
        "👇 <i>Boshqa sayyorani tanlang yoki orqaga qayting:</i>" if lang == "uz"
        else ("👇 <i>Выберите другую планету или вернитесь назад:</i>" if lang == "ru"
        else "👇 <i>Select another planet or go back:</i>")
    )
    caption = f"🪐 <b>{title} Sayyorasi</b>\n\n{desc}\n\n{prompt_select}"
    markup = get_single_planet_keyboard(planet_id, lang=lang)

    img_path_or_url = resolve_planet_image(p.get("image"))
    done = False

    if img_path_or_url:
        try:
            photo = FSInputFile(img_path_or_url) if os.path.exists(img_path_or_url) else URLInputFile(img_path_or_url)
            if callback.message.photo:
                await callback.message.edit_media(
                    media=InputMediaPhoto(media=photo, caption=caption, parse_mode="HTML"),
                    reply_markup=markup
                )
                done = True
            else:
                await callback.message.answer_photo(
                    photo=photo,
                    caption=caption,
                    reply_markup=markup,
                    parse_mode="HTML"
                )
                done = True
        except Exception as e:
            logger.warning(f"Rasm ko'rsatishda xato: {e}")

    if not done:
        try:
            await callback.message.edit_text(
                caption,
                reply_markup=markup,
                parse_mode="HTML"
            )
        except Exception:
            await callback.message.answer(
                caption,
                reply_markup=markup,
                parse_mode="HTML"
            )

    asyncio.create_task(_async_send_voice_note(callback.message, f"{title} sayyorasiga xush kelibsiz! {desc}", user_id, lang=lang))

# Boshqa barcha erkin savol va xabarlar (AI Antigravity integratsiyasi: matn + ovozli javob)
@router.message(F.text)
async def default_message_handler(message: Message) -> None:
    user_id = message.from_user.id
    lang = get_user_lang(user_id)
    t = TEXTS.get(lang, TEXTS["uz"])
    user_text = message.text.strip()
    user_text_lower = user_text.lower()

    if any(k in user_text_lower for k in ["shoxrux komiljonov", "kichik alloma asoschisi", "kim yaratgan"]):
        await startup_info_handler(message)
        return

    await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)

    child_age = get_user_age_num(user_id)
    child_gender = get_user_gender(user_id)
    ai_reply = None
    audio_bytes = None
    try:
        from gemini_ai import ask_ai_with_voice
        ai_reply, audio_bytes = await asyncio.to_thread(ask_ai_with_voice, user_text, lang, user_id, child_age, child_gender)
    except Exception as e:
        logger.warning(f"AI so'rovida xatolik: {e}")

    if not ai_reply:
        ai_reply = f"Salom! Kichik Alloma ovozli Mini Appiga kirish uchun '{t['btn_chat']}' tugmasini bosing! 🎙️✨"

    # 1. Matnli javobni yuborish
    await message.answer(
        html.escape(ai_reply),
        reply_markup=get_main_keyboard(lang),
        parse_mode="HTML"
    )

    # 2. Yozilgan matnni to'liq o'qib beruvchi ovozli xabar
    if audio_bytes:
        try:
            await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.RECORD_VOICE)
            caption = "🎙️ <i>Kichik Alloma AI ovozi</i>" if lang == "uz" else ("🎙️ <i>Голос Kichik Alloma AI</i>" if lang == "ru" else "🎙️ <i>Kichik Alloma AI Voice</i>")
            await message.answer_voice(
                voice=BufferedInputFile(audio_bytes, filename="alloma_voice.mp3"),
                caption=caption,
                parse_mode="HTML"
            )
            return
        except Exception as e:
            logger.warning(f"Audio bytes yuborishda xato: {e}")

    asyncio.create_task(_async_send_voice_note(message, ai_reply, user_id, lang=lang))


async def _voice_chat_via_antigravity(ogg_path: str, lang: str = "uz", child_age: int = None, child_gender: str = ""):
    """Telegram ovozli xabarni AI Antigravity /api/voice-chat ga yuborish"""
    try:
        base_url = os.getenv("AI_ANTIGRAVITY_URL", "http://127.0.0.1:2001").rstrip("/")
        req_lang = "ru-RU" if lang == "ru" else ("en-US" if lang == "en" else "uz-UZ")
        timeout = aiohttp.ClientTimeout(total=28.0)
        with open(ogg_path, "rb") as f:
            audio_data = f.read()
        form = aiohttp.FormData()
        form.add_field("audio_file", audio_data, filename="voice.ogg", content_type="audio/ogg")
        form.add_field("language", req_lang)
        if child_age is not None:
            form.add_field("child_age", str(int(child_age)))
        if child_gender:
            form.add_field("child_gender", child_gender)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(f"{base_url}/api/voice-chat", data=form) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    spoken = (data.get("transcribed_text") or data.get("transcription") or "").strip()
                    reply_txt = (data.get("text") or data.get("response") or "").strip()
                    b64 = data.get("audio_base64") or ""
                    aud_bytes = None
                    if b64.startswith("data:audio") and "," in b64:
                        aud_bytes = base64.b64decode(b64.split(",", 1)[1])
                    if spoken and reply_txt:
                        return spoken, reply_txt, aud_bytes
    except Exception as e:
        logger.debug(f"AI Antigravity voice-chat skip: {e}")
    return None, None, None


# Ovozli xabarlar kelganda yoki /voice komandasi
@router.message(Command("voice"))
@router.message(Command("ovoz"))
@router.message(F.voice)
async def default_voice_handler(message: Message) -> None:
    user_id = message.from_user.id
    lang = get_user_lang(user_id)
    child_age = get_user_age_num(user_id)
    child_gender = get_user_gender(user_id)
    t = TEXTS.get(lang, TEXTS["uz"])

    if message.voice:
        local_ogg = f"user_voice_{user_id}_{message.message_id}.ogg"
        try:
            await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)

            file_info = await message.bot.get_file(message.voice.file_id)
            await message.bot.download_file(file_info.file_path, local_ogg)

            # 1. AI Antigravity /api/voice-chat (STT + Universal AI + Edge-TTS)
            user_spoken_text, ai_reply, audio_bytes = await _voice_chat_via_antigravity(
                local_ogg, lang=lang, child_age=child_age, child_gender=child_gender
            )

            # 2. Zaxira: Lokal STT + ask_ai_with_voice
            if not user_spoken_text:
                from elevenlabs_service import transcribe_voice
                from gemini_ai import ask_ai_with_voice
                user_spoken_text = await asyncio.to_thread(transcribe_voice, local_ogg, lang)
                if user_spoken_text and len(user_spoken_text.strip()) > 1:
                    ai_reply, audio_bytes = await asyncio.to_thread(
                        ask_ai_with_voice, user_spoken_text, lang, user_id, child_age, child_gender
                    )

            if os.path.exists(local_ogg):
                try:
                    os.remove(local_ogg)
                except Exception:
                    pass

            if user_spoken_text and len(user_spoken_text.strip()) > 1 and ai_reply:
                heard_label = "👂 <b>Sizni eshitdim:</b>" if lang == "uz" else ("👂 <b>Я услышал:</b>" if lang == "ru" else "👂 <b>I heard:</b>")
                reply_caption = f"{heard_label} <i>\"{html.escape(user_spoken_text)}\"</i>\n\n{html.escape(ai_reply)}"

                await message.answer(
                    reply_caption,
                    reply_markup=get_main_keyboard(lang),
                    parse_mode="HTML"
                )
                if audio_bytes:
                    try:
                        await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.RECORD_VOICE)
                        caption = "🎙️ <i>Kichik Alloma AI ovozi</i>" if lang == "uz" else ("🎙️ <i>Голос Kichik Alloma AI</i>" if lang == "ru" else "🎙️ <i>Kichik Alloma AI Voice</i>")
                        await message.answer_voice(
                            voice=BufferedInputFile(audio_bytes, filename="alloma_voice.mp3"),
                            caption=caption,
                            parse_mode="HTML"
                        )
                        return
                    except Exception as e:
                        logger.warning(f"Voice answer xatosi: {e}")

                asyncio.create_task(_async_send_voice_note(message, ai_reply, user_id, lang=lang))
                return

        except Exception as err:
            logger.warning(f"Ovozli xabarni qayta ishlashda xatolik: {err}")
            if os.path.exists(local_ogg):
                try:
                    os.remove(local_ogg)
                except Exception:
                    pass

    voice_text = "Salom, kichik allomam! Menga xohlagan savolingizni ovozli xabar orqali yuboring, darhol ovozda va matnda javob beraman!" if lang == "uz" else ("Привет, друг! Отправь мне голосовое сообщение, и я отвечу голосом и текстом!" if lang == "ru" else "Hello friend! Send me a voice message and I'll reply with both text and voice!")
    await message.answer(
        f"🎙️ <b>Kichik Alloma AI:</b>\n\n{voice_text}\n\nMini App: <b>'{t['btn_chat']}'</b> 🌟",
        reply_markup=get_main_keyboard(lang),
        parse_mode="HTML"
    )
    asyncio.create_task(_async_send_voice_note(message, voice_text, user_id, lang=lang))
