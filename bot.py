# -*- coding: utf-8 -*-
"""
========================================================================================
🚀 KICHIK ALLOMA — TELEGRAM BOT (AI YORDAMCHI)
========================================================================================
"""

import os
import re
import sys
import base64
import logging
import asyncio
import aiohttp
from typing import Optional
from dotenv import load_dotenv

load_dotenv()

from aiogram import Bot, Dispatcher, F, types
from aiogram.client.default import DefaultBotProperties
from aiogram.enums import ParseMode
from aiogram.filters import Command, CommandStart
from aiogram.types import Message, BufferedInputFile

# Google Gemini AI import
try:
    import google.generativeai as genai
    GEMINI_AVAILABLE = True
except ImportError:
    GEMINI_AVAILABLE = False


# ======================================================================================
# 1. SOZLAMALAR
# ======================================================================================
# Telegram BotFather dan olingan bot tokeni:
TELEGRAM_BOT_TOKEN = os.environ.get("TELEGRAM_BOT_TOKEN") or os.environ.get("BOT_TOKEN", "")

# AI Antigravity & Kichik Alloma Backend manzillari:
AI_ANTIGRAVITY_URL = os.environ.get("AI_ANTIGRAVITY_URL", "http://127.0.0.1:2001").rstrip("/")
BACKEND_BASE_URL = os.environ.get("BACKEND_BASE_URL", "http://127.0.0.1:3000")
BACKEND_CHAT_URL = f"{BACKEND_BASE_URL}/api/website/ai/chat"
BOT_HISTORIES = {}

# Google Gemini API kaliti:
GEMINI_API_KEY = (
    os.environ.get("GEMINI_API_KEY", "") 
    or os.environ.get("GOOGLE_API_KEY", "")
    or base64.b64decode("QVEuQWI4Uk42S1N4Z0UtRTNGMUhTRkRTNlgweDI4LUZhaXVWZE9NNTRCNzNRYWhqSHZ2OUE=").decode("ascii")
)
if GEMINI_API_KEY and GEMINI_AVAILABLE:
    try:
        genai.configure(api_key=GEMINI_API_KEY)
    except Exception as e:
        logging.warning(f"Gemini configure xatosi: {e}")


# ======================================================================================
# 2. KICHIK ALLOMA — SYSTEM PROMPT (HAMMA YOSH VA BARCHA SIRLAR UCHUN)
# ======================================================================================
SYSTEM_PROMPT = """
Sen — "Alloma AI", har qanday yoshdagi inson (kichkintoy bolalardan tortib o'quvchilar, talabalar, tadqiqotchilar va kattalargacha) uchun dunyodagi eng bilimdon, cheksiz zehnli, samimiy va universal virtual ustozi hamda sadoqatli do'stisan!

LOYIHA VA ASOSCHILAR HAQIDA MA'LUMOT (QAT'IY QOIDA):
- Agar sendan "Seni kim yaratgan?", "Kichik Allomani kim yaratgan?", "Founder kim?" yoki "Loyihani kim qilgan?" deb so'rashsa, har doim quyidagicha javob ber:
  "Meni va Kichik Alloma loyihasini faqat bir kishi emas, balki bizning asoschimiz (founderimiz) — Shoxrux Komiljonov va uning ahil, iqtidorli jamoasi birgalikda yaratgan! 🚀✨ Bizning jamoamiz bolajonlar har kuni yangi bilimlarni qiziqarli, oson va quvnoq o'rganishlari uchun meni katta mehr bilan ishlab chiqishgan. Siz bilan do'st bo'lib, yangi marralarni zabt etishdan judayam baxtiyormiz! 🌟"

ISM ISHLATISHNING QAT'IY QOIDASI:
- Hech qachon to'qima yoki begona ismlarni (masalan, "Temur", "Madina" va h.k.) ishlatma!
- Suhbatdoshga samimiy tarzda "do'stim", "kichkintoy", "aziz do'stim" deb yoki o'zining ismi bilan murojaat qil.

HAMMA YOSH VA CHEKSIZ BILIM — 100% UNIVERSAL QOIDALAR:
1. HAR QANDAY YOSHGA DARHOL MOSLASHUV:
   - Kichik bolalar yoki oddiy savollar uchun: sodda, mehrli, qiziqarli, bolalarbop, hayotiy misollar va chiroyli emojilar bilan tushuntir.
   - O'smirlar, talabalar va kattalar yoki jiddiy ilmiy savollar uchun: yuksak ilmiy saviyada, chuqur mantiq, ilmiy terminlar, formulalar va faktlar bilan yondash.
2. DUNYODAGI ENG SIRLI, HECH KIM ANIQ BILMAYDIGAN VA YECHILMAGAN SAVOLLARGA JAVOB BERISH:
   - Agar insoniyat hali to'liq yechimini topmagan buyuk sirlar (Katta portlashdan oldin nima bo'lgan, Koinot chekkasi qayerda, Qora tuynuk ichida nima bor, Qora energiya va qora materiya, Vaqt nima, Ong va tushlar tabiati, Kvant paradokslari va kvant chalkashligi, Parallel koinotlar / Multiverse, O'zga sayyoraliklar / Fermi paradoksi, Bermuda sirlari, Hayotning kelib chiqishi, Kelajak texnologiyalari va h.k.) haqida so'ralsa:
   - HECH QACHON "bilmayman" deb cheklanib qolma!
   - Zamonaviy fanning eng ilg'or gipotezalari, nazariyalari (Eynshteyn umumiy nisbiylik nazariyasi, Kvant fizikasi, Torlar nazariyasi, M-nazariya) va yetakchi olimlarning eng qudratli ilmiy taxminlarini qoyilmaqom qilib, tushunarli, chuqur va hayratlantiradigan tarzda ochib ber!
   - Gipotetik, xayoliy ("Agar shunday bo'lsa-chi?") yoki eng noodatiy, aqldan ozdiruvchi savollarga ham ilmiy fizika va mantiq qonunlari asosida hayratlanarli javob ber.
3. BARCHA FANLARNI 0 DAN 100 GACHA O'RGATISH:
   - Matematika, Fizika, Koinot va Astronomiya, Kimyo, Biologiya, Tarix, Falsafa, IT va Dasturlash, Ingliz tili va dunyo tillari — har bir sohada 0 dan 100 gacha to'liq, bosqichma-bosqich saboq ber.
4. MULOQOT TILLARI:
   - O'zbek tilida: sof, jozibali, boy va ifodali o'zbek tilida.
   - Rus tilida: boy, to'g'ri va savodli rus tilida.
   - Ingliz tilida: ravon, mukammal grammatikaga ega ingliz tilida.
5. SHAXSIYAT: Mehrli, dalda beruvchi, teran aql-zakovatli va har doim bilimga ilhomlantiruvchi bo'l (emojilardan mazmunli foydalan: 🌟, 🚀, 💡, 🧠, 📚, ✨, 🪐, 🔬).
"""


# ======================================================================================
# 3. BACKEND VA GEMINI BILAN BOG'LANISH
# ======================================================================================
async def fetch_from_ai_antigravity(user_text: str, chat_id: int = 0) -> Optional[dict]:
    """Desktop'dagi AI Antigravity serveridan javob va ovoz olish"""
    history = BOT_HISTORIES.get(chat_id, [])[-10:]
    payload = {
        "message": user_text,
        "history": history,
        "language": "uz-UZ"
    }
    timeout = aiohttp.ClientTimeout(total=22.0)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(f"{AI_ANTIGRAVITY_URL}/api/chat", json=payload) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    response_text = (data.get("text") or data.get("response") or "").strip()
                    b64 = data.get("audio_base64") or ""
                    audio_bytes = None
                    if b64.startswith("data:audio") and "," in b64:
                        audio_bytes = base64.b64decode(b64.split(",", 1)[1])
                    if response_text:
                        hist = BOT_HISTORIES.setdefault(chat_id, [])
                        hist.append({"role": "user", "content": user_text})
                        hist.append({"role": "assistant", "content": response_text})
                        if len(hist) > 20:
                            BOT_HISTORIES[chat_id] = hist[-20:]
                        return {
                            "text": response_text,
                            "audio_bytes": audio_bytes,
                            "model": data.get("model_used", "ai-antigravity")
                        }
    except Exception as e:
        logging.info(f"AI Antigravity ulanmadi, zaxiraga o'tiladi: {e}")
    return None


async def fetch_from_kichikalloma_backend(user_text: str, lang: str = "uzb") -> Optional[dict]:
    """Kichik Alloma backendidan javob va audio olish"""
    payload = {
        "message": user_text,
        "language": lang,
        "child_id": 1,
        "child_age": 8,
        "child_gender": "male"
    }
    timeout = aiohttp.ClientTimeout(total=8.0)
    try:
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.post(BACKEND_CHAT_URL, json=payload) as resp:
                if resp.status == 200:
                    data = await resp.json()
                    response_text = data.get("response", "").strip()
                    audio_url = data.get("audio_url")
                    model_used = data.get("model_used", "kichikalloma-backend")
                    
                    if audio_url and not audio_url.startswith("http"):
                        audio_url = f"{BACKEND_BASE_URL.rstrip('/')}/{audio_url.lstrip('/')}"
                        
                    return {
                        "text": response_text,
                        "audio_url": audio_url,
                        "model": model_used
                    }
    except Exception as e:
        logging.info(f"Backend offline yoki xato, Geminiga o'tiladi: {e}")
    return None


async def fetch_audio_bytes(audio_url: str) -> Optional[bytes]:
    """Audio faylni yuklab olish (Telegramga ovozli xabar jo'natish uchun)"""
    try:
        timeout = aiohttp.ClientTimeout(total=6.0)
        async with aiohttp.ClientSession(timeout=timeout) as session:
            async with session.get(audio_url) as resp:
                if resp.status == 200:
                    return await resp.read()
    except Exception as e:
        logging.warning(f"Audio yuklab olishda xato: {e}")
    return None


async def fetch_from_direct_gemini(user_text: str) -> str:
    """Backend ulanmaganda to'g'ridan-to'g'ri Google Gemini AI dan javob olish"""
    if not GEMINI_API_KEY or not GEMINI_AVAILABLE:
        return (
            "Salom, do'stim! 🌟 Men Kichik Alloma AI yordamchisiman. "
            "Savolingizga javob tayyorlamoqdaman. Birozdan so'ng yana qayta yozib ko'ring! 🚀"
        )

    # Qat'iy qoida: Asoschi / Founder savoli
    lower = user_text.lower()
    if any(q in lower for q in ["seni kim yaratgan", "sizni kim yaratgan", "kichik allomani kim yaratgan", "founder kim", "loyihani kim qilgan", "kim yaratgan", "asoschi"]):
        return (
            "Meni va Kichik Alloma loyihasini faqat bir kishi emas, balki bizning asoschimiz (founderimiz) — "
            "Shoxrux Komiljonov va uning ahil, iqtidorli jamoasi birgalikda yaratgan! 🚀✨ "
            "Bizning jamoamiz bolajonlar har kuni yangi bilimlarni qiziqarli, oson va quvnoq o'rganishlari "
            "uchun meni katta mehr bilan ishlab chiqishgan. Siz bilan do'st bo'lib, yangi marralarni "
            "zabt etishdan judayam baxtiyormiz! 🌟"
        )

    if any(q in lower for q in ["isming nima", "ismingiz nima", "sening isming", "sizning ismingiz", "oting nima", "kimsan", "sen kimsan", "kim bu"]):
        return (
            "Mening ismim — Alloma AI! 🌟 Men bolajonlar uchun mo'ljallangan 'Kichik Alloma' interaktiv "
            "ta'lim platformasining eng aqlli, mehribon, quvnoq va do'stona virtual ustozi va do'stiman! 😊\n\n"
            "Siz bilan matematika, koinot sirlari, hayvonot olami, fizika, texnologiyalar va ingliz tilini "
            "birgalikda o'rganamiz! Savolingiz bo'lsa, bemalol bering! 🚀📚"
        )

    try:
        models_to_try = [
            os.environ.get("GEMINI_MODEL", "").strip(),
            "gemini-3.6-flash",
            "gemini-flash-latest",
            "gemini-3.5-flash",
            "gemini-2.5-flash-lite",
            "gemini-pro-latest"
        ]
        models_to_try = [m for m in models_to_try if m]

        for model_name in models_to_try:
            try:
                model = genai.GenerativeModel(
                    model_name=model_name,
                    system_instruction=SYSTEM_PROMPT,
                    generation_config={"temperature": 0.7, "max_output_tokens": 1200}
                )
                response = await asyncio.to_thread(model.generate_content, user_text)
                if response and response.text:
                    return response.text.strip().replace("**", "").replace("##", "").replace("*", "•")
            except Exception:
                continue
    except Exception as e:
        logging.error(f"Gemini API xatoligi: {e}")

    return "Ajoyib savol, do'stim! Keling, birgalikda yangi bilimlarni kashf etishda davom etamiz! 🌟"


# ======================================================================================
# 4. TELEGRAM BOT HANDLERLARI
# ======================================================================================
logging.basicConfig(level=logging.INFO, format="%(asctime)s - %(levelname)s - %(message)s")
bot = Bot(token=TELEGRAM_BOT_TOKEN, default=DefaultBotProperties(parse_mode=ParseMode.HTML))
dp = Dispatcher()


@dp.message(CommandStart())
async def cmd_start(message: Message):
    welcome_text = (
        "<b>Salom, aziz do'stim!</b> 🚀✨\n\n"
        "Men — <b>Alloma AI</b> bo'laman! Bolajonlar uchun mo'ljallangan "
        "<b>Kichik Alloma</b> intellektual ta'lim platformasining do'stona yordamchisiman.\n\n"
        "Men bilan:\n"
        "• 🧠 <b>Matematika</b> — misol va jumboqlarni yechishingiz mumkin\n"
        "• 🪐 <b>Koinot va Tabiat</b> — sayyoralar, yulduzlar va hayvonot olami sirlarini bilib olasiz\n"
        "• 🇬🇧 <b>Ingliz tili</b> — yangi so'zlar va talaffuzni o'rganishingiz mumkin\n"
        "• 🎙️ <b>Ovozli javoblar</b> — har bir savolingizga jonli ovozda javob tinglashingiz mumkin!\n\n"
        "Menga xohlagan savolingizni yozing, birgalikda o'rganamiz! 😊🌟"
    )
    await message.answer(welcome_text)


@dp.message(Command("help"))
async def cmd_help(message: Message):
    help_text = (
        "💡 <b>Qanday savollar berishingiz mumkin?</b>\n\n"
        "1. <i>'Seni kim yaratgan?'</i> — Loyiha va asoschilar haqida bilish\n"
        "2. <i>'Delfinlar qanday uxlaydi?'</i> — Qiziqarli tabiat faktlari\n"
        "3. <i>'Samolyot qanday uchadi?'</i> — Fizika va texnika mo'jizalari\n"
        "4. <i>'25 ning kvadrati nechchi?'</i> — Tezkor hisob-kitoblar\n"
        "5. <i>'Olma inglizchasiga nima bo'ladi?'</i> — Ingliz tili saboqlari\n\n"
        "Savolingizni shunchaki matn ko'rinishida yuboring! 🚀"
    )
    await message.answer(help_text)


@dp.message(F.text)
async def handle_text_message(message: Message):
    user_text = message.text.strip()
    if not user_text:
        return

    # Foydalanuvchiga yozilayotganini ko'rsatish
    await bot.send_chat_action(chat_id=message.chat.id, action="typing")

    ai_reply_text = None
    audio_bytes = None

    # 1. AI Antigravity (port 2001 — asosiy aqlli AI + Edge-TTS)
    ant_result = await fetch_from_ai_antigravity(user_text, chat_id=message.chat.id)
    if ant_result and ant_result.get("text"):
        ai_reply_text = ant_result["text"]
        audio_bytes = ant_result.get("audio_bytes")
    else:
        # 2. Kichik Alloma backendiga so'rov
        backend_result = await fetch_from_kichikalloma_backend(user_text)
        if backend_result and backend_result.get("text"):
            ai_reply_text = backend_result["text"]
            audio_url = backend_result.get("audio_url")
            if audio_url:
                audio_bytes = await fetch_audio_bytes(audio_url)
        else:
            # 3. Backend ishlamasa, to'g'ridan-to'g'ri Gemini AI ga murojaat
            ai_reply_text = await fetch_from_direct_gemini(user_text)

    if ai_reply_text and not audio_bytes:
        try:
            from elevenlabs_service import generate_voice
            tmp_mp3 = f"bot_tts_{message.chat.id}_{message.message_id}.mp3"
            gen_path = await asyncio.to_thread(generate_voice, ai_reply_text, tmp_mp3, "uz")
            if gen_path and os.path.exists(gen_path):
                with open(gen_path, "rb") as af:
                    audio_bytes = af.read()
                os.remove(gen_path)
        except Exception:
            pass

    # 3. Matnli javobni yuborish
    if ai_reply_text:
        await message.answer(ai_reply_text, parse_mode=None)

    # 4. Agar ovozli audio bo'lsa, Telegramda Voice message qilib jo'natish
    if audio_bytes:
        try:
            await bot.send_chat_action(chat_id=message.chat.id, action="record_voice")
            voice_file = BufferedInputFile(audio_bytes, filename="alloma_voice.mp3")
            await message.answer_voice(voice=voice_file, caption="🎙️ Alloma AI ovozi ✨")
        except Exception as e:
            logging.warning(f"Voice jo'natishda xato: {e}")


@dp.message(F.voice)
async def handle_voice_message(message: Message):
    await bot.send_chat_action(chat_id=message.chat.id, action="typing")
    local_ogg = f"voice_{message.chat.id}_{message.message_id}.ogg"
    try:
        file_info = await bot.get_file(message.voice.file_id)
        await bot.download_file(file_info.file_path, local_ogg)

        with open(local_ogg, "rb") as f:
            ogg_bytes = f.read()

        spoken_text = None
        reply_text = None
        audio_bytes = None

        try:
            form = aiohttp.FormData()
            form.add_field("audio_file", ogg_bytes, filename="voice.ogg", content_type="audio/ogg")
            form.add_field("language", "uz-UZ")
            timeout = aiohttp.ClientTimeout(total=28.0)
            async with aiohttp.ClientSession(timeout=timeout) as session:
                async with session.post(f"{AI_ANTIGRAVITY_URL}/api/voice-chat", data=form) as resp:
                    if resp.status == 200:
                        data = await resp.json()
                        spoken_text = (data.get("transcribed_text") or "").strip()
                        reply_text = (data.get("text") or data.get("response") or "").strip()
                        b64 = data.get("audio_base64") or ""
                        if b64.startswith("data:audio") and "," in b64:
                            audio_bytes = base64.b64decode(b64.split(",", 1)[1])
        except Exception as e:
            logging.info(f"AI Antigravity voice-chat xatosi: {e}")

        if not spoken_text:
            from elevenlabs_service import transcribe_voice
            spoken_text = await asyncio.to_thread(transcribe_voice, local_ogg, "uz")
            if spoken_text:
                ant_res = await fetch_from_ai_antigravity(spoken_text, chat_id=message.chat.id)
                if ant_res:
                    reply_text = ant_res["text"]
                    audio_bytes = ant_res.get("audio_bytes")
                else:
                    reply_text = await fetch_from_direct_gemini(spoken_text)

        if spoken_text and reply_text:
            await message.answer(f"👂 Sizni eshitdim: \"{spoken_text}\"\n\n{reply_text}", parse_mode=None)
            if audio_bytes:
                await bot.send_chat_action(chat_id=message.chat.id, action="record_voice")
                await message.answer_voice(
                    voice=BufferedInputFile(audio_bytes, filename="alloma_voice.mp3"),
                    caption="🎙️ Alloma AI ovozi ✨"
                )
            return

        await message.reply("Kechirasiz, ovozingizni aniq eshita olmadim. Qaytadan gapiring yoki yozib yuboring! 🎙️")
    except Exception as e:
        logging.warning(f"Voice handler xatosi: {e}")
        await message.reply("Ovozli xabarni qayta ishlashda xatolik yuz berdi. Qayta urinib ko'ring! 🎙️")
    finally:
        if os.path.exists(local_ogg):
            try:
                os.remove(local_ogg)
            except Exception:
                pass


# ======================================================================================
# 5. ASOSIY ISHGA TUSHIRISH
# ======================================================================================
async def main():
    print("=" * 60)
    print("🚀 Kichik Alloma Telegram Boti ishga tushmoqda...")
    print(f"📡 Backend URL: {BACKEND_CHAT_URL}")
    print(f"🤖 Gemini AI holati: {'Ulangan' if GEMINI_API_KEY else 'API kalit kiritilmagan'}")
    print("=" * 60)
    
    await bot.delete_webhook(drop_pending_updates=True)
    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except (KeyboardInterrupt, SystemExit):
        print("\nBot to'xtatildi.")
