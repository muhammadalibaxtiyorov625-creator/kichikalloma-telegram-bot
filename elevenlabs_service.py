import os
import re
import hashlib
import logging
import asyncio
import subprocess

logger = logging.getLogger(__name__)

# Edge-TTS import
try:
    import edge_tts
    EDGE_TTS_AVAILABLE = True
except ImportError:
    EDGE_TTS_AVAILABLE = False

# ImageIO-FFmpeg va SpeechRecognition import (Aniq STT uchun)
try:
    import imageio_ffmpeg
    import speech_recognition as sr
    STT_AVAILABLE = True
except ImportError:
    imageio_ffmpeg = None
    sr = None
    STT_AVAILABLE = False

# ElevenLabs import (zaxira uchun)
try:
    from elevenlabs.client import ElevenLabs
    from elevenlabs import save, VoiceSettings
    ELEVENLABS_AVAILABLE = True
except ImportError:
    ELEVENLABS_AVAILABLE = False

ELEVENLABS_API_KEY = os.getenv('ELEVENLABS_API_KEY', 'sk_730428986b5e2df84bb1601f8031b460b3e147879b38be3c')
CACHE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "audio_cache")
os.makedirs(CACHE_DIR, exist_ok=True)


def sanitize_text_for_speech(text: str, lang: str = "uz") -> str:
    """
    Ovoz uchun matnni tozalash:
    - HTML teglar, emoji va ortiqcha belgilar olib tashlanadi
    - URL lar tabiiy so'zga almashtiriladi
    - Matematik belgilar o'qiladigan so'zlarga o'giriladi
    - Yozilgan matn to'liq (2500 belgigacha) o'qib beriladi
    """
    if not text:
        return ""
    clean = re.sub(r'<[^>]+>', ' ', text)
    clean = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', clean)
    clean = re.sub(r'https?://[^\s]+', 'ushbu havola', clean)
    clean = re.sub(
        r'[\U0001F000-\U0001FFFF'
        r'\U00002702-\U000027B0'
        r'\U000024C2-\U0001F251'
        r'\U0001f926-\U0001f937'
        r'\u200d\u2640-\u2642'
        r'\u2600-\u2B55'
        r'\u23cf\u23e9\u231a\ufe0f\u3030]+',
        '', clean, flags=re.UNICODE
    )
    clean = re.sub(r'\[[^\]]{1,40}\]', '', clean)
    clean = clean.replace('o‘', "o'").replace('O‘', "O'").replace('oʻ', "o'").replace('Oʻ', "O'")
    clean = clean.replace('g‘', "g'").replace('G‘', "G'").replace('gʻ', "g'").replace('Gʻ', "G'")
    clean = clean.replace('’', "'").replace('ʻ', "'").replace('ʼ', "'")
    clean = clean.replace('—', ', ').replace('–', ', ').replace('•', '. ')
    clean = clean.replace('×', " ko'paytiruv ").replace('÷', " bo'luv ")
    clean = clean.replace('²', ' kvadrati').replace('³', ' kubi')
    clean = clean.replace('√', ' ildiz ostida ').replace('%', ' foiz')
    clean = re.sub(r'(?<=\d)\s*\+\s*(?=\d)', " qo'shuv ", clean)
    clean = re.sub(r'(?<=\d)\s*\-\s*(?=\d)', " ayiruv ", clean)
    clean = re.sub(r'(?<=\d)\s*\*\s*(?=\d)', " ko'paytiruv ", clean)
    clean = re.sub(r'(?<=\d)\s*/\s*(?=\d)', " bo'luv ", clean)
    clean = re.sub(r'\s*=\s*', " teng ", clean)
    clean = re.sub(r'[*#_`~>|►▶→↓↑«»]', ' ', clean)
    clean = re.sub(r'\s+([.,!?])', r'\1', clean)
    clean = re.sub(r'\s+', ' ', clean).strip()
    if len(clean) > 2500:
        cut = clean[:2500].rfind('.')
        clean = clean[:cut + 1] if cut > 800 else clean[:2500] + '.'
    return clean


def _pick_voice(clean_text: str, lang: str = "uz", child_age: int = None, child_gender: str = "") -> tuple[str, str, str]:
    """Matn tiliga, bola yoshi va jinsiga mos tabiiy Microsoft Neural ovoz tanlash."""
    g = (child_gender or "").strip().lower()
    is_boy = g in ("male", "boy", "ogil", "o'g'il", "erkak")
    is_girl = g in ("female", "girl", "qiz", "ayol")

    rate_uz = "-4%" if (child_age is not None and child_age <= 8) else "-2%"
    p, r = "+0Hz", rate_uz

    if re.search(r'[\uac00-\ud7a3]', clean_text):
        return ("ko-KR-InJoonNeural" if is_boy else "ko-KR-SunHiNeural"), p, r
    cyr = len(re.findall(r'[\u0400-\u04FF]', clean_text))
    if lang == "ru" or (cyr > len(clean_text) * 0.3 and len(clean_text) > 4):
        return ("ru-RU-SvetlanaNeural" if is_girl else "ru-RU-DmitryNeural"), p, r
    if lang == "en":
        return ("en-US-AvaMultilingualNeural" if is_girl else "en-US-AndrewMultilingualNeural"), p, r
    if is_girl:
        return "uz-UZ-MadinaNeural", p, r
    if is_boy:
        return "uz-UZ-SardorNeural", p, r
    return os.getenv("VOICE_NAME_UZ", "uz-UZ-SardorNeural"), p, r


def transcribe_voice(audio_file_path: str, lang: str = "uz") -> str:
    """Ovozli xabarni (STT) tinglab matnga aylantirish: 1) Google STT, 2) Groq Whisper, 3) ElevenLabs."""
    if not os.path.exists(audio_file_path):
        return None

    stt_lang = "ru-RU" if lang == "ru" else ("en-US" if lang == "en" else "uz-UZ")

    # 1-USUL: Google Speech Recognition + FFmpeg
    if STT_AVAILABLE and imageio_ffmpeg and sr:
        temp_wav = audio_file_path + ".temp.wav"
        try:
            ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
            cmd = [
                ffmpeg_exe, "-y", "-i", audio_file_path,
                "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le",
                temp_wav
            ]
            res = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15)
            if res.returncode == 0 and os.path.exists(temp_wav):
                r = sr.Recognizer()
                with sr.AudioFile(temp_wav) as source:
                    audio = r.record(source)
                try:
                    text = r.recognize_google(audio, language=stt_lang)
                    if text and len(text.strip()) > 0:
                        logger.info(f"SpeechRecognition ({stt_lang}): {text}")
                        return text.strip()
                except Exception:
                    pass
        except Exception as e:
            logger.warning(f"Google STT xatosi: {e}")
        finally:
            if os.path.exists(temp_wav):
                try:
                    os.remove(temp_wav)
                except Exception:
                    pass

    # 2-USUL: Groq Whisper-large-v3
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    if groq_key:
        try:
            import urllib.request
            import json as _json
            # Try via httpx if installed
            import httpx
            w_lang = "ru" if lang == "ru" else ("en" if lang == "en" else "uz")
            with open(audio_file_path, "rb") as f:
                data_dict = {"model": "whisper-large-v3", "language": w_lang}
                if w_lang == "uz":
                    data_dict["prompt"] = "Salom Alloma, O'zbekcha lotin yozuvida suhbat."
                resp = httpx.post(
                    "https://api.groq.com/openai/v1/audio/transcriptions",
                    headers={"Authorization": f"Bearer {groq_key}"},
                    files={"file": (os.path.basename(audio_file_path), f, "audio/ogg")},
                    data=data_dict,
                    timeout=20.0
                )
                if resp.status_code == 200:
                    txt = resp.json().get("text", "").strip()
                    if txt:
                        return txt
        except Exception as e:
            logger.warning(f"Groq Whisper STT xatosi: {e}")

    # 3-USUL: ElevenLabs Scribe zaxirasi
    if ELEVENLABS_AVAILABLE and ELEVENLABS_API_KEY:
        try:
            client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
            with open(audio_file_path, "rb") as f:
                res = client.speech_to_text.convert(
                    file=f,
                    model_id="scribe_v1",
                    language_code=lang if lang in ["uz", "ru", "en"] else "uz"
                )
                text = res.text.strip() if res and hasattr(res, "text") else ""
                if text:
                    logger.info(f"ElevenLabs STT: {text}")
                    return text
        except Exception as e:
            logger.error(f"ElevenLabs STT xatolik: {e}")

    return None


def generate_voice(text: str, output_path: str = 'javob.mp3', lang: str = 'uz', child_age: int = None, child_gender: str = "") -> str:
    """Matnni Microsoft Neural Edge-TTS orqali tabiiy ovozga aylantirish"""
    try:
        clean_text = sanitize_text_for_speech(text, lang)
        if not clean_text or len(clean_text.strip()) < 2:
            clean_text = "Salom, do'stim! Sizga yordam berishdan xursandman."

        voice_name, pitch, rate = _pick_voice(clean_text, lang, child_age=child_age, child_gender=child_gender)

        # 1. Tezkor kesh tekshiruvi
        text_hash = hashlib.md5(f"{lang}:{voice_name}:{pitch}:{rate}:{clean_text}".encode('utf-8')).hexdigest()
        cached_file = os.path.join(CACHE_DIR, f"{text_hash}.mp3")
        if os.path.exists(cached_file) and os.path.getsize(cached_file) > 1000:
            import shutil
            shutil.copy2(cached_file, output_path)
            return output_path

        # 2. Microsoft Edge-TTS orqali jonli, tabiiy ovoz
        if EDGE_TTS_AVAILABLE:
            try:
                async def _gen():
                    comm = edge_tts.Communicate(clean_text, voice=voice_name, rate=rate, pitch=pitch)
                    await comm.save(cached_file)

                try:
                    loop = asyncio.get_event_loop()
                    if loop.is_running():
                        import concurrent.futures
                        with concurrent.futures.ThreadPoolExecutor() as pool:
                            pool.submit(lambda: asyncio.run(_gen())).result(timeout=25)
                    else:
                        asyncio.run(_gen())
                except Exception:
                    asyncio.run(_gen())

                if os.path.exists(cached_file) and os.path.getsize(cached_file) > 1000:
                    import shutil
                    shutil.copy2(cached_file, output_path)
                    logger.info(f"Edge-TTS ({voice_name}) ovoz yaratildi.")
                    return output_path
            except Exception as edge_err:
                logger.warning(f"Edge-TTS xatosi: {edge_err}")

        # 3. Zaxira: ElevenLabs
        if ELEVENLABS_AVAILABLE and ELEVENLABS_API_KEY:
            client = ElevenLabs(api_key=ELEVENLABS_API_KEY)
            audio = client.text_to_speech.convert(
                text=clean_text,
                voice_id='JBFqnCBsd6RMkjVDRZzb',
                model_id='eleven_multilingual_v2',
                voice_settings=VoiceSettings(stability=0.5, similarity_boost=0.75)
            )
            save(audio, cached_file)
            import shutil
            shutil.copy2(cached_file, output_path)
            return output_path

    except Exception as e:
        logger.error(f"Ovoz yaratishda umumiy xatolik: {e}")

    return None
