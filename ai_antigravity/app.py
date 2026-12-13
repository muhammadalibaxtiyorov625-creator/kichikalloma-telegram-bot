import os
import re
import json
import base64
import asyncio
import tempfile
import subprocess
from typing import List, Optional
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from dotenv import load_dotenv
import edge_tts
import httpx
import anthropic

from prompts import CHILDREN_TUTOR_SYSTEM_PROMPT
from smart_tutor import generate_socratic_response, solve_math
from web_search import async_search_google, is_search_needed
from translator import (
    google_translate_async,
    parse_natural_translation_query,
    get_voice_for_lang_code,
    LANGUAGE_VOICES
)

# .env yuklash
load_dotenv(override=True)

try:
    import imageio_ffmpeg
    import speech_recognition as sr
    STT_LOCAL_AVAILABLE = True
except ImportError:
    imageio_ffmpeg = None
    sr = None
    STT_LOCAL_AVAILABLE = False

app = FastAPI(title="Kichik Alloma & Bilag'on - Universal Ovozli AI Agent")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


class ChatMessage(BaseModel):
    role: str  # "user" yoki "assistant"
    content: str


class ChatRequest(BaseModel):
    message: str
    history: Optional[List[ChatMessage]] = []
    language: Optional[str] = "uz-UZ"
    voice: Optional[str] = None
    child_age: Optional[int] = None
    child_gender: Optional[str] = None


class TtsRequest(BaseModel):
    text: str
    language: Optional[str] = "uz-UZ"
    voice: Optional[str] = None
    child_age: Optional[int] = None
    child_gender: Optional[str] = None


class TranslateRequest(BaseModel):
    text: str
    target_lang: Optional[str] = "auto"
    source_lang: Optional[str] = "auto"
    voice: Optional[str] = None
    child_age: Optional[int] = None
    child_gender: Optional[str] = None


class SaveKeyRequest(BaseModel):
    api_key: str
    model: Optional[str] = "claude-3-5-sonnet-20241022"


def get_api_key() -> str:
    return os.getenv("ANTHROPIC_API_KEY", "").strip()


def is_valid_key(key: str) -> bool:
    if not key or "SIZNING_KALITINGIZ" in key:
        return False
    return key.startswith("sk-") or len(key) > 15


COMMON_EN_WORDS = {
    'the', 'be', 'to', 'of', 'and', 'a', 'in', 'that', 'have', 'i', 'it', 'for', 'not', 'on', 'with',
    'he', 'as', 'you', 'do', 'at', 'this', 'but', 'his', 'by', 'from', 'they', 'we', 'say', 'her',
    'she', 'or', 'an', 'will', 'my', 'one', 'all', 'would', 'there', 'their', 'what', 'so', 'up',
    'out', 'if', 'about', 'who', 'get', 'which', 'go', 'me', 'when', 'make', 'can', 'like', 'time',
    'no', 'just', 'him', 'know', 'take', 'people', 'into', 'year', 'your', 'good', 'some', 'could',
    'them', 'see', 'other', 'than', 'then', 'now', 'look', 'only', 'come', 'its', 'over', 'think',
    'also', 'back', 'after', 'use', 'two', 'how', 'our', 'work', 'first', 'well', 'way', 'even',
    'new', 'want', 'because', 'any', 'these', 'give', 'day', 'most', 'us', 'hello', 'hi', 'hey',
    'welcome', 'friend', 'today', 'tomorrow', 'yesterday', 'please', 'thanks', 'thank', 'is', 'are',
    'am', 'was', 'were', 'been', 'cat', 'dog', 'apple', 'sun', 'star', 'book', 'boy', 'girl', 'play',
    'tell', 'story', 'speak', 'talk', 'english', 'yes', 'cool', 'fine', 'song', 'music', 'listen',
    'here', 'watch', 'video'
}

COMMON_UZ_WORDS = {
    'bu', 'va', 'bilan', 'uchun', 'ham', 'emas', 'kerak', 'bor', 'yoq', 'yoki',
    'juda', 'katta', 'kichik', 'bolalar', 'bolajon', 'ustoz', 'salom', 'rahmat', 'albatta',
    'mana', 'ha', 'shunday', 'men', 'sen', 'biz', 'siz', 'ular', 'qanday', 'nima', 'qayerda',
    'qachon', 'chunki', 'shuning', 'qilish', 'boladi', 'edi', 'ekan', 'deb', 'ushbu', 'sayt',
    'havola', 'qoshiq', 'musiqa', 'eshitish', 'mumkin', 'videoni', 'tomosha', 'qiling', 'topdim',
    'havolasi', 'orqali', 'tinglashingiz', 'dost', 'bilim', 'sayyora', 'koinot', 'olma', 'kitob'
}


def detect_language(text: str) -> str:
    """Matn tilini aniqlaydi: 'ko', 'en', 'uz', 'ru'."""
    t_clean = re.sub(r'https?://[^\s]+', '', text or '')
    t_lower = t_clean.lower()

    hangul_chars = len(re.findall(r'[\uac00-\ud7a3\u1100-\u11ff\u3130-\u318f]', t_clean))
    if hangul_chars >= 2:
        return 'ko'
    if any(p in t_lower for p in ['koreyscha gapir', 'koreys tilida gapir', 'koreyscha orgat', "koreyscha o'rgat", 'speak korean', 'in korean']):
        return 'ko'

    uz_requests = [
        'ozbekcha', "o'zbekcha", 'uzbekcha', 'uzb', 'tarjima', 'tarjima qil',
        'ozbek tiliga', "o'zbek tiliga", 'ozbekchaga', "o'zbekchaga",
        'ozbekchasini', "o'zbekchasini", "o'zbek tilida", "ozbek tilida",
        'endi buni ozbekcha', "endi buni o'zbekcha", 'endi ozbekcha', "endi o'zbekcha"
    ]
    if any(p in t_lower for p in uz_requests):
        return 'uz'

    if any(p in t_lower for p in ['inglizcha gapir', 'inglizcha gaplash', 'ingliz tilida gapir', 'speak english', 'in english', 'say in english']):
        return 'en'

    cyrillic_chars = len(re.findall(r'[\u0400-\u04FF]', t_clean))
    if cyrillic_chars > len(t_clean) * 0.3 and len(t_clean) > 4:
        return 'ru'

    words = re.findall(r'[a-zA-Z]+', t_lower)
    if not words:
        return 'uz'

    uz_matches = sum(1 for w in words if w in COMMON_UZ_WORDS)
    en_matches = sum(1 for w in words if w in COMMON_EN_WORDS)

    if uz_matches > en_matches:
        return 'uz'
    if en_matches > uz_matches and (en_matches >= 2 or len(words) <= 3):
        return 'en'
    if len(words) > 0 and en_matches / len(words) >= 0.45:
        return 'en'

    return 'uz'


def resolve_voice_choice(
    lang: str,
    requested_voice: Optional[str] = None,
    child_age: Optional[int] = None,
    child_gender: Optional[str] = None
) -> tuple[str, str, str]:
    """Til, yosh va jinsga mos tabiiy Neural ovoz, pitch va rate qaytaradi."""
    req_v = (requested_voice or "").strip().lower()
    g = (child_gender or "").strip().lower()
    is_boy = (g in ("male", "boy", "ogil", "o'g'il", "erkak")) or (not g and req_v == "sardor")
    is_girl = (g in ("female", "girl", "qiz", "ayol")) or (not g and req_v == "madina")

    # Agar aniq ovoz nomi so'ralgan bo'lsa
    if req_v == "sardor" and "en" not in (lang or "").lower() and "ru" not in (lang or "").lower() and "ko" not in (lang or "").lower():
        is_boy, is_girl = True, False
    elif req_v == "madina" and "en" not in (lang or "").lower() and "ru" not in (lang or "").lower() and "ko" not in (lang or "").lower():
        is_boy, is_girl = False, True

    young_kid = child_age is not None and child_age <= 8
    lang_lower = (lang or "uz").lower()

    if "ko" in lang_lower or "kr" in lang_lower:
        return ("ko-KR-InJoonNeural" if is_boy else os.getenv("VOICE_NAME_KO", "ko-KR-SunHiNeural")), "+0Hz", "-3%"
    if "ru" in lang_lower:
        return ("ru-RU-DmitryNeural" if is_boy else os.getenv("VOICE_NAME_RU", "ru-RU-SvetlanaNeural")), "+0Hz", "-2%"
    if "en" in lang_lower:
        if is_boy:
            return "en-US-AndrewMultilingualNeural", "+0Hz", ("-4%" if young_kid else "+0%")
        return "en-US-AvaMultilingualNeural", "+0Hz", ("-4%" if young_kid else "+0%")

    rate_uz = "-4%" if young_kid else "-2%"
    if is_boy:
        return "uz-UZ-SardorNeural", "+0Hz", rate_uz
    return "uz-UZ-MadinaNeural", "+0Hz", rate_uz


def strip_thinking_and_markdown(text: str) -> str:
    """LLM javobidan <think> bloklarini va ortiqcha markdown belgilarini tozalaydi."""
    if not text:
        return ""
    cleaned = re.sub(r'<think>[\s\S]*?</think>', '', text, flags=re.IGNORECASE)
    cleaned = re.sub(r'```[\s\S]*?```', lambda m: m.group(0).replace('```', ''), cleaned)
    cleaned = cleaned.replace('**', '').replace('##', '').replace('###', '')
    cleaned = re.sub(r'^[\*\-]\s+', '• ', cleaned, flags=re.MULTILINE)
    return cleaned.strip()


def clean_for_speech(text: str) -> str:
    """Ovozli nutq (Edge-TTS) uchun matnni tabiiy va ravon o'qiladigan qiladi."""
    if not text:
        return ""
    clean = strip_thinking_and_markdown(text)
    # HTML teglar
    clean = re.sub(r'<[^>]+>', ' ', clean)
    # Markdown havolalari [Matn](url) -> Matn
    clean = re.sub(r'\[([^\]]+)\]\([^)]+\)', r'\1', clean)
    # URL larni tabiiy so'zga almashtirish
    clean = re.sub(r'https?://[^\s]+', 'ushbu havola', clean)
    # Qavs ichidagi fonetik transkripsiyalarni olib tashlash (agar uzun bo'lsa ovozni buzmasin)
    clean = re.sub(r'\[[^\]]{1,40}\]', '', clean)
    # O'zbekcha tutuq belgilarini (o', g', ') Edge-TTS ravon o'qishi uchun standartlashtirish
    clean = clean.replace('o‘', "o'").replace('O‘', "O'").replace('oʻ', "o'").replace('Oʻ', "O'")
    clean = clean.replace('g‘', "g'").replace('G‘', "G'").replace('gʻ', "g'").replace('Gʻ', "G'")
    clean = clean.replace('’', "'").replace('ʻ', "'").replace('ʼ', "'")
    clean = clean.replace('—', ', ').replace('–', ', ').replace('•', '. ')
    # Matematik belgilar va birliklarni talaffuzga moslash
    clean = clean.replace('×', " ko'paytiruv ").replace('÷', " bo'luv ")
    clean = clean.replace('²', ' kvadrati').replace('³', ' kubi')
    clean = clean.replace('√', ' ildiz ostida ').replace('%', ' foiz')
    clean = re.sub(r'(?<=\d)\s*\+\s*(?=\d)', " qo'shuv ", clean)
    clean = re.sub(r'(?<=\d)\s*\-\s*(?=\d)', " ayiruv ", clean)
    clean = re.sub(r'(?<=\d)\s*\*\s*(?=\d)', " ko'paytiruv ", clean)
    clean = re.sub(r'(?<=\d)\s*/\s*(?=\d)', " bo'luv ", clean)
    clean = re.sub(r'\s*=\s*', " teng ", clean)
    # Emojilarni va maxsus belgilarni tozalash
    clean = re.compile('[\U00010000-\U0010ffff\u2600-\u27BF]', flags=re.UNICODE).sub(' ', clean)
    clean = re.sub(r'[*#_`~>|►▶→↓↑«»]', ' ', clean)
    clean = re.sub(r'\s+([.,!?])', r'\1', clean)
    clean = re.sub(r'\s+', ' ', clean).strip()
    # Edge-TTS uchun xavfsiz maksimal uzunlik (to'liq o'qib berishi uchun)
    if len(clean) > 2800:
        cut = clean[:2800].rfind('.')
        clean = clean[:cut + 1] if cut > 1000 else clean[:2800] + '.'
    return clean


async def _synthesize_edge_bytes(text: str, voice_name: str, pitch: str = "+0Hz", rate: str = "+0%") -> bytes:
    """Bitta segment uchun Edge-TTS MP3 baytlarini oladi (qayta urinish bilan)."""
    for attempt in range(2):
        try:
            communicate = edge_tts.Communicate(text, voice_name, pitch=pitch, rate=rate)
            audio_bytes = bytearray()
            async for chunk in communicate.stream():
                if chunk["type"] == "audio":
                    audio_bytes.extend(chunk["data"])
            if len(audio_bytes) > 0:
                return bytes(audio_bytes)
        except Exception as e:
            if attempt == 1:
                print(f"TTS xatosi ({voice_name}): {e}")
            await asyncio.sleep(0.2)
    return b""


def _looks_like_english_phrase(phrase: str) -> bool:
    """Qo'shtirnoq ichidagi matn haqiqiy inglizcha so'z yoki gap ekanini tekshiradi."""
    p = phrase.strip()
    if not p or len(p) < 2 or len(p) > 160:
        return False
    # Agar o'zbekcha maxsus apostrof/harf yoki kirill/koreys bo'lsa ingliz emas
    if re.search(r"[\u0400-\u04FF\uac00-\ud7a3]", p):
        return False
    if re.search(r"(?:o'|g'|sh|ch|ng\b|lar\b|ning\b|dagi\b|degan\b|uchun\b|bilan\b)", p.lower()):
        return False
    words = re.findall(r"[a-zA-Z]+", p.lower())
    if not words:
        return False
    # Kamida bitta inglizcha so'z yoki sof ASCII so'z bo'lsa
    if any(w in COMMON_EN_WORDS for w in words):
        return True
    # Ingliz harflari (w, x, c, th, ee, oo, tion, ing)
    if re.search(r"(w|th|ee|oo|tion|ing\b|[a-z]{3,})", p.lower()) and "'" not in p:
        return len(words) <= 6 and not any(w in COMMON_UZ_WORDS for w in words)
    return False


def _split_uz_and_en_segments(clean_text: str) -> list[tuple[str, str]]:
    """O'zbekcha matn ichidagi qo'shtirnoqli inglizcha so'z/gaplarni ajratib beradi."""
    parts = re.split(r'("[^"]{2,160}")', clean_text)
    segments = []
    for part in parts:
        if not part or not part.strip():
            continue
        if part.startswith('"') and part.endswith('"'):
            inner = part[1:-1].strip()
            if _looks_like_english_phrase(inner):
                segments.append((inner, "en"))
            else:
                segments.append((inner, "uz"))
        else:
            txt = part.strip(" ,;:-")
            if txt and re.search(r'[a-zA-Z0-9\u0400-\u04FF]', txt):
                segments.append((part.strip(), "uz"))
    return segments


async def generate_speech_base64(
    text: str,
    voice_name: str,
    pitch: str = "+0Hz",
    rate: str = "+0%",
    primary_lang: str = "uz",
    child_age: Optional[int] = None,
    child_gender: Optional[str] = None
) -> str:
    """Edge-TTS yordamida tabiiy audio (o'zbekcha ichida inglizcha so'zlar haqiqiy Amerika ovozida!) yaratadi."""
    try:
        clean_text = clean_for_speech(text)
        if not clean_text:
            return ""

        # Agar asosiy matn o'zbekcha bo'lsa va ichida qo'shtirnoqli inglizcha so'z/gap bo'lsa — ikki tilli sintez!
        if primary_lang == "uz" and '"' in clean_text and imageio_ffmpeg is not None:
            segs = _split_uz_and_en_segments(clean_text)
            has_en = any(l == "en" for _, l in segs)
            has_uz = any(l == "uz" for _, l in segs)
            if has_en and has_uz and 2 <= len(segs) <= 10:
                en_voice, en_pitch, en_rate = resolve_voice_choice("en", None, child_age=child_age, child_gender=child_gender)
                seg_audios = []
                ok = True
                for seg_txt, seg_lang in segs:
                    if seg_lang == "en":
                        b = await _synthesize_edge_bytes(seg_txt, en_voice, en_pitch, en_rate)
                    else:
                        b = await _synthesize_edge_bytes(seg_txt, voice_name, pitch, rate)
                    if not b:
                        ok = False
                        break
                    seg_audios.append(b)
                if ok and seg_audios:
                    def _concat_mp3(chunks: list[bytes]) -> bytes:
                        ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
                        tmp_files = []
                        list_file = tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8")
                        out_file = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
                        out_file.close()
                        try:
                            for ch in chunks:
                                tf = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
                                tf.write(ch)
                                tf.close()
                                tmp_files.append(tf.name)
                                safe_p = tf.name.replace("\\", "/")
                                list_file.write(f"file '{safe_p}'\n")
                            list_file.close()
                            res = subprocess.run(
                                [ffmpeg_exe, "-y", "-f", "concat", "-safe", "0", "-i", list_file.name, "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "64k", out_file.name],
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15
                            )
                            if res.returncode == 0 and os.path.exists(out_file.name) and os.path.getsize(out_file.name) > 500:
                                with open(out_file.name, "rb") as f:
                                    return f.read()
                        finally:
                            for p in tmp_files + [list_file.name, out_file.name]:
                                try:
                                    os.remove(p)
                                except Exception:
                                    pass
                        return b""

                    merged = await asyncio.to_thread(_concat_mp3, seg_audios)
                    if merged:
                        b64_str = base64.b64encode(merged).decode("utf-8")
                        return f"data:audio/mp3;base64,{b64_str}"

        audio_bytes = await _synthesize_edge_bytes(clean_text, voice_name, pitch=pitch, rate=rate)
        if len(audio_bytes) > 0:
            b64_str = base64.b64encode(audio_bytes).decode("utf-8")
            return f"data:audio/mp3;base64,{b64_str}"
    except Exception as e:
        print(f"TTS xatosi ({voice_name}): {e}")
    return ""


async def transcribe_audio_bytes(audio_bytes: bytes, lang: str = "uz-UZ", filename: str = "voice.webm") -> str:
    """Audio faylni matnga aylantirish: 1) Google STT + FFmpeg, 2) Groq Whisper-large-v3 zaxira."""
    if not audio_bytes or len(audio_bytes) < 200:
        return ""

    lang_l = (lang or "uz").lower()
    if "ru" in lang_l:
        stt_lang, w_lang = "ru-RU", "ru"
    elif "en" in lang_l:
        stt_lang, w_lang = "en-US", "en"
    elif "ko" in lang_l:
        stt_lang, w_lang = "ko-KR", "ko"
    else:
        stt_lang, w_lang = "uz-UZ", "uz"

    # 1. Google Speech Recognition (O'zbekcha uchun juda aniq)
    if STT_LOCAL_AVAILABLE and imageio_ffmpeg and sr:
        in_path = None
        wav_path = None
        try:
            ext = os.path.splitext(filename)[1] or ".webm"
            with tempfile.NamedTemporaryFile(suffix=ext, delete=False) as tf:
                tf.write(audio_bytes)
                in_path = tf.name
            wav_path = in_path + ".wav"
            ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
            cmd = [
                ffmpeg_exe, "-y", "-i", in_path,
                "-ar", "16000", "-ac", "1", "-c:a", "pcm_s16le",
                wav_path
            ]
            res = await asyncio.to_thread(
                subprocess.run, cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15
            )
            if res.returncode == 0 and os.path.exists(wav_path):
                def _rec():
                    r = sr.Recognizer()
                    with sr.AudioFile(wav_path) as source:
                        aud = r.record(source)
                    return r.recognize_google(aud, language=stt_lang)

                text = await asyncio.to_thread(_rec)
                if text and text.strip():
                    return text.strip()
        except Exception as e:
            print(f"[Google STT Notice]: {e}")
        finally:
            for p in (in_path, wav_path):
                if p and os.path.exists(p):
                    try:
                        os.remove(p)
                    except Exception:
                        pass

    # 2. Groq Whisper-large-v3 zaxira
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    if groq_key:
        try:
            prompt_hint = "Salom Alloma, O'zbekcha lotin yozuvida suhbat." if w_lang == "uz" else ""
            async with httpx.AsyncClient(timeout=20.0) as client:
                files = {"file": (filename or "voice.webm", audio_bytes, "audio/webm")}
                data = {"model": "whisper-large-v3", "language": w_lang}
                if prompt_hint:
                    data["prompt"] = prompt_hint
                resp = await client.post(
                    "https://api.groq.com/openai/v1/audio/transcriptions",
                    headers={"Authorization": f"Bearer {groq_key}"},
                    files=files,
                    data=data
                )
                if resp.status_code == 200:
                    txt = resp.json().get("text", "").strip()
                    if txt:
                        return txt
        except Exception as e:
            print(f"[Groq Whisper STT Error]: {e}")

    return ""


async def query_groq_ai(messages: list, system_prompt: str) -> tuple[Optional[str], Optional[str]]:
    """Groq orqali har qanday savolga tezkor, faktik va universal aqlli javob oladi."""
    groq_key = os.getenv("GROQ_API_KEY", "").strip()
    if not groq_key:
        return None, None
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {groq_key}",
        "User-Agent": "KichikAllomaAI/2.0",
        "Content-Type": "application/json"
    }
    candidate_models = [
        ("openai/gpt-oss-120b", "Alloma GPT-120B (Groq)"),
        ("qwen/qwen3.8-27b", "Alloma Qwen-27B (Groq)"),
        ("openai/gpt-oss-20b", "Alloma GPT-20B (Groq)")
    ]
    for model_id, label in candidate_models:
        payload = {
            "model": model_id,
            "messages": [{"role": "system", "content": system_prompt}] + messages,
            "max_tokens": 1400,
            "temperature": 0.65
        }
        try:
            async with httpx.AsyncClient(timeout=22.0) as client:
                resp = await client.post(url, headers=headers, json=payload)
                if resp.status_code == 200:
                    data = resp.json()
                    content = data["choices"][0]["message"].get("content", "").strip()
                    content = strip_thinking_and_markdown(content)
                    if content:
                        return content, label
                else:
                    print(f"Groq ({model_id}) xatosi ({resp.status_code}): {resp.text[:120]}")
        except Exception as e:
            print(f"Groq ({model_id}) ulanish xatosi: {e}")
    return None, None


async def query_claude_ai(api_key: str, messages: list, system_prompt: str) -> Optional[str]:
    """Claude API orqali javob oladi."""
    if not is_valid_key(api_key):
        return None
    model_name = os.getenv("CLAUDE_MODEL", "claude-3-5-sonnet-20241022")
    try:
        base_url = os.getenv("ANTHROPIC_BASE_URL", "").strip() or None
        client = anthropic.Anthropic(api_key=api_key, base_url=base_url) if base_url else anthropic.Anthropic(api_key=api_key)
        claude_response = await asyncio.to_thread(
            client.messages.create,
            model=model_name,
            max_tokens=1200,
            system=system_prompt,
            messages=messages
        )
        if claude_response and claude_response.content:
            return strip_thinking_and_markdown(claude_response.content[0].text.strip())
    except Exception as e:
        print(f"Claude API xatosi ({e})")
    return None


@app.get("/api/status")
async def get_status():
    api_key = get_api_key()
    groq_ready = bool(os.getenv("GROQ_API_KEY", "").strip())
    return {
        "status": "online",
        "configured": is_valid_key(api_key) or groq_ready,
        "groq_ready": groq_ready,
        "model": "openai/gpt-oss-120b",
        "voices": {
            "uz": os.getenv("VOICE_NAME_UZ", "uz-UZ-MadinaNeural"),
            "uz_male": "uz-UZ-SardorNeural",
            "uz_female": "uz-UZ-MadinaNeural",
            "ru": os.getenv("VOICE_NAME_RU", "ru-RU-SvetlanaNeural"),
            "en": os.getenv("VOICE_NAME_EN", "en-US-JennyNeural"),
            "ko": os.getenv("VOICE_NAME_KO", "ko-KR-SunHiNeural"),
        }
    }


@app.post("/api/save-key")
async def save_key(req: SaveKeyRequest):
    new_key = req.api_key.strip()
    if not new_key.startswith("sk-ant-"):
        raise HTTPException(status_code=400, detail="Kalit formati noto'g'ri. Claude API kaliti 'sk-ant-' bilan boshlanishi kerak.")

    env_path = os.path.join(os.path.dirname(__file__), ".env")
    lines = []
    if os.path.exists(env_path):
        with open(env_path, "r", encoding="utf-8") as f:
            lines = f.readlines()

    key_written = False
    model_written = False
    new_lines = []
    for line in lines:
        if line.startswith("ANTHROPIC_API_KEY="):
            new_lines.append(f"ANTHROPIC_API_KEY={new_key}\n")
            key_written = True
        elif line.startswith("CLAUDE_MODEL=") and req.model:
            new_lines.append(f"CLAUDE_MODEL={req.model}\n")
            model_written = True
        else:
            new_lines.append(line)

    if not key_written:
        new_lines.append(f"\nANTHROPIC_API_KEY={new_key}\n")
    if not model_written and req.model:
        new_lines.append(f"CLAUDE_MODEL={req.model}\n")

    with open(env_path, "w", encoding="utf-8") as f:
        f.writelines(new_lines)

    load_dotenv(override=True)
    os.environ["ANTHROPIC_API_KEY"] = new_key
    if req.model:
        os.environ["CLAUDE_MODEL"] = req.model

    return {"status": "success", "message": "API kalit muvaffaqiyatli saqlandi!"}


def is_noise(text: str) -> bool:
    """Mikrofon shovqini natijasida paydo bo'ladigan tasodifiy raqamlar ketma-ketligini aniqlash."""
    clean = text.strip()
    digits_only = re.sub(r'[\s\-_]', '', clean)
    if digits_only.isdigit() and len(digits_only) > 6 and not any(op in clean for op in ['+', '-', '*', '/', 'x', 'X', ':', 'qosh', 'ayir']):
        return True
    return False


def build_age_gender_instruction(child_age: Optional[int], child_gender: Optional[str]) -> str:
    """Bolaning tanlagan yoshi (7-11) va jinsiga (o'g'il/qiz) mos pedagogik ohang yaratadi."""
    g = (child_gender or "").strip().lower()
    is_boy = g in ("male", "boy", "ogil", "o'g'il", "erkak")
    is_girl = g in ("female", "girl", "qiz", "ayol")

    if not child_age and not is_boy and not is_girl:
        return ""

    parts = []
    if is_boy:
        parts.append("SUHBATDOSH JINSI: O'g'il bola. Unga samimiy tarzda 'polvonim', 'botir do'stim', 'zukko do'stim' deb murojaat qil (misollarda kosmos, raketalar, texnika, sport yoki sarguzashtlardan foydalanish mumkin).")
    elif is_girl:
        parts.append("SUHBATDOSH JINSI: Qiz bola. Unga samimiy tarzda 'malikam', 'zukko qizaloq', 'aziz do'stim' deb murojaat qil (misollarda tabiat, yulduzlar, ijod, ertaklar va go'zal kashfiyotlardan foydalanish mumkin).")

    if child_age:
        if child_age <= 8:
            parts.append(
                f"FOYDALANUVCHI YOSHI: {child_age} yosh (Kichik yoshdagi bola). "
                "Juda sodda, iliq, quvnoq va ertakona hayotiy misollar bilan tushuntir, murakkab atamalarni oddiy tilga o'gir."
            )
        elif child_age <= 10:
            parts.append(
                f"FOYDALANUVCHI YOSHI: {child_age} yosh (Zukko maktab o'quvchisi). "
                "Do'stona, qiziqarli va kashfiyotchilik ruhida aniq faktlar va misollar bilan tushuntir."
            )
        else:
            parts.append(
                f"FOYDALANUVCHI YOSHI: {child_age} yosh (Yosh alloma / o'smir). "
                "Aqlli tengdosh ustoz sifatida aniq faktlar, sabab-oqibatlar va chuqurroq ilmiy/texnik misollar bilan tushuntir."
            )
    return "\n" + "\n".join(parts) + "\n"


async def run_ai_pipeline(
    user_msg: str,
    history: Optional[List[ChatMessage]] = None,
    language: str = "uz-UZ",
    requested_voice: Optional[str] = None,
    child_age: Optional[int] = None,
    child_gender: Optional[str] = None
) -> dict:
    """Matnli savolga universal AI javob + to'liq ovozli (Edge-TTS) audio yaratadi."""
    user_msg = (user_msg or "").strip()

    # 0. Tasodifiy shovqin
    if not user_msg or is_noise(user_msg):
        msg = "Uzr do'stim, ovozingiz biroz noaniq eshitildi. Qaytadan aytib bera olasizmi?"
        voice_name, pitch, rate = resolve_voice_choice(language, requested_voice, child_age=child_age, child_gender=child_gender)
        audio_b64 = await generate_speech_base64(msg, voice_name, pitch=pitch, rate=rate, primary_lang="uz", child_age=child_age, child_gender=child_gender)
        return {
            "status": "success",
            "text": msg,
            "response": msg,
            "audio_base64": audio_b64,
            "model_used": "Alloma AI",
            "google_searched": False,
            "detected_lang": "uz",
            "voice_used": voice_name
        }

    # 1. Aniq matematik hisoblar (100% aniqlik)
    math_ans = solve_math(user_msg)
    if math_ans:
        voice_name, pitch, rate = resolve_voice_choice("uz", requested_voice, child_age=child_age, child_gender=child_gender)
        audio_b64 = await generate_speech_base64(math_ans, voice_name, pitch=pitch, rate=rate, primary_lang="uz", child_age=child_age, child_gender=child_gender)
        return {
            "status": "success",
            "text": math_ans,
            "response": math_ans,
            "audio_base64": audio_b64,
            "model_used": "Alloma Matematik Daho",
            "google_searched": False,
            "detected_lang": "uz",
            "voice_used": voice_name
        }

    # 1.5. Tabiiy tarjima savollari ("what uzb tilida qanday bo'ladi?", "olma koreyscha nima?") -> Google Translate
    tr_phrase, tr_target = parse_natural_translation_query(user_msg)
    gt_result = None
    if tr_phrase and tr_target:
        gt_result = await google_translate_async(tr_phrase, tr_target)

    # 2. Suhbat tarixini shakllantirish
    formatted_messages = []
    if history:
        for item in history[-10:]:
            if item.role in ["user", "assistant"] and item.content.strip():
                formatted_messages.append({"role": item.role, "content": item.content.strip()})
    formatted_messages.append({"role": "user", "content": user_msg})

    # 3. Til, yosh, jins va qidiruv konteksti
    google_searched = False
    system_prompt = CHILDREN_TUTOR_SYSTEM_PROMPT + build_age_gender_instruction(child_age, child_gender)
    user_lang = detect_language(user_msg)
    user_msg_lower = user_msg.lower()

    if gt_result:
        rom_note = f" (talaffuzi/o'qilishi: {gt_result['romanization']})" if gt_result.get("romanization") else ""
        system_prompt += f"""

GOOGLE TRANSLATE ANIQ NATIJASI:
- Asl so'z/matn: "{tr_phrase}"
- Maqsad til: {gt_result['target_name']} ({gt_result['target_lang']})
- Google Translate tarjimasi: "{gt_result['translated']}"{rom_note}

Ko'rsatma: Foydalanuvchiga yuqoridagi Google Translate tarjimasini aniq aytib tushuntir, tarjima qilingan so'z/ibora va qisqa misolni qo'shtirnoq ichida yoz!
"""
    elif any(p in user_msg_lower for p in ['tarjima', 'ozbekcha', "o'zbekcha", 'ozbek tiliga', "o'zbek tiliga", 'ozbekchasini', "o'zbekchasini"]):
        system_prompt = "IMPORTANT: THE USER IS ASKING TO TRANSLATE OR EXPLAIN IN UZBEK. Reply in warm, clear, natural UZBEK.\n\n" + system_prompt
    elif user_lang == "en" or any(p in user_msg_lower for p in ['ingliz tilida gaplash', 'inglizcha gaplash', 'inglizcha gapir', 'speak english']):
        system_prompt = "IMPORTANT: THE USER WANTS TO SPEAK IN ENGLISH. Reply 100% in fluent, natural, encouraging native American English! Do not use Uzbek unless they ask for a translation.\n\n" + system_prompt
    elif user_lang == "ru":
        system_prompt = "IMPORTANT: THE USER IS SPEAKING IN RUSSIAN. Reply in fluent, literate, warm Russian.\n\n" + system_prompt
    elif user_lang == "ko":
        system_prompt = "IMPORTANT: THE USER IS SPEAKING OR ASKING ABOUT KOREAN. Explain clearly with Hangul and pronunciation.\n\n" + system_prompt

    if is_search_needed(user_msg):
        search_info = await async_search_google(user_msg)
        if search_info:
            google_searched = True
            system_prompt += f"""

JONLI INTERNET VA VIKIPEDIYA QIDIRUV NATIJALARI:
\"\"\"{search_info}\"\"\"

Ko'rsatma: Yuqoridagi ma'lumotlarga tayanib, aniq, yangi va to'g'ri faktik javob ber. Yulduzcha (*) yoki ortiqcha belgilar ishlatma.
"""

    reply_text = None
    model_used = None

    # 4. Groq LLM (GPT-OSS 120B -> Qwen 27B -> GPT-OSS 20B)
    if os.getenv("GROQ_API_KEY", "").strip():
        reply_text, groq_label = await query_groq_ai(formatted_messages, system_prompt)
        if reply_text:
            model_used = f"{groq_label} + Web" if google_searched else groq_label

    # 5. Claude API zaxirasi
    if not reply_text:
        claude_key = get_api_key()
        if is_valid_key(claude_key):
            reply_text = await query_claude_ai(claude_key, formatted_messages, system_prompt)
            if reply_text:
                model_used = "Claude + Web" if google_searched else os.getenv("CLAUDE_MODEL", "Claude-3.5")

    # 6. Offline Sokratik Ustoz zaxirasi
    if not reply_text:
        reply_text = generate_socratic_response(user_msg, language or "uz-UZ")
        model_used = "Alloma Aqlli Ustoz"

    display_text = strip_thinking_and_markdown(reply_text)
    if gt_result and not model_used.endswith("Google Translate"):
        model_used = f"{model_used} + Google Translate" if model_used else "Google Translate"
    speech_lang = detect_language(display_text)
    voice_name, pitch, rate = resolve_voice_choice(speech_lang, requested_voice, child_age=child_age, child_gender=child_gender)

    # Agar maqsad til o'zbekcha/inglizcha bo'lmagan boshqa til bo'lsa (masalan koreys, arab, turk, rus, fransuz),
    # avval tarjima qilingan iborani haqiqiy o'sha til ovozida sintez qilib, tushuntirish bilan birga beramiz
    audio_b64 = ""
    if gt_result and gt_result["target_lang"] not in ("uz", "en"):
        g = (child_gender or "").strip().lower()
        is_boy = g in ("male", "boy", "ogil", "o'g'il", "erkak") or (not g and (requested_voice or "").lower() == "sardor")
        target_voice = get_voice_for_lang_code(gt_result["target_lang"], is_boy=is_boy)
        uz_bytes = await _synthesize_edge_bytes(clean_for_speech(display_text), voice_name, pitch=pitch, rate=rate)
        tr_bytes = await _synthesize_edge_bytes(gt_result["translated"], target_voice)
        if uz_bytes and tr_bytes and imageio_ffmpeg is not None:
            def _stitch_two(b1: bytes, b2: bytes) -> bytes:
                ffmpeg_exe = imageio_ffmpeg.get_ffmpeg_exe()
                tmp_files = []
                list_file = tempfile.NamedTemporaryFile(mode="w", suffix=".txt", delete=False, encoding="utf-8")
                out_file = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
                out_file.close()
                try:
                    for ch in (b1, b2):
                        tf = tempfile.NamedTemporaryFile(suffix=".mp3", delete=False)
                        tf.write(ch)
                        tf.close()
                        tmp_files.append(tf.name)
                        safe_p = tf.name.replace("\\", "/")
                        list_file.write(f"file '{safe_p}'\n")
                    list_file.close()
                    res = subprocess.run(
                        [ffmpeg_exe, "-y", "-f", "concat", "-safe", "0", "-i", list_file.name, "-ar", "24000", "-ac", "1", "-c:a", "libmp3lame", "-b:a", "64k", out_file.name],
                        stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=15
                    )
                    if res.returncode == 0 and os.path.exists(out_file.name):
                        with open(out_file.name, "rb") as f:
                            return f.read()
                finally:
                    for p in tmp_files + [list_file.name, out_file.name]:
                        try:
                            os.remove(p)
                        except Exception:
                            pass
                return b""
            merged = await asyncio.to_thread(_stitch_two, uz_bytes, tr_bytes)
            if merged:
                audio_b64 = f"data:audio/mp3;base64,{base64.b64encode(merged).decode('utf-8')}"

    if not audio_b64:
        audio_b64 = await generate_speech_base64(
            display_text,
            voice_name,
            pitch=pitch,
            rate=rate,
            primary_lang=speech_lang,
            child_age=child_age,
            child_gender=child_gender
        )

    return {
        "status": "success",
        "text": display_text,
        "response": display_text,
        "audio_base64": audio_b64,
        "model_used": model_used,
        "google_searched": google_searched,
        "detected_lang": speech_lang,
        "voice_used": voice_name
    }


@app.post("/api/chat")
async def chat_endpoint(req: ChatRequest):
    return await run_ai_pipeline(
        user_msg=req.message,
        history=req.history,
        language=req.language or "uz-UZ",
        requested_voice=req.voice,
        child_age=req.child_age,
        child_gender=req.child_gender
    )


@app.post("/api/tts")
async def tts_endpoint(req: TtsRequest):
    """Berilgan matnni Edge-TTS orqali tabiiy MP3 base64 ovozga aylantiradi."""
    text = (req.text or "").strip()
    if not text:
        raise HTTPException(status_code=400, detail="Matn bo'sh bo'lishi mumkin emas")
    lang = detect_language(text) if not req.language or req.language == "auto" else req.language
    voice_name, pitch, rate = resolve_voice_choice(lang, req.voice, child_age=req.child_age, child_gender=req.child_gender)
    audio_b64 = await generate_speech_base64(
        text,
        voice_name,
        pitch=pitch,
        rate=rate,
        primary_lang=lang,
        child_age=req.child_age,
        child_gender=req.child_gender
    )
    return {
        "status": "success",
        "audio_base64": audio_b64,
        "voice_used": voice_name,
        "detected_lang": lang
    }


@app.post("/api/translate")
async def translate_endpoint(req: TranslateRequest):
    """Google Translate bilan to'g'ridan-to'g'ri tarjima + haqiqiy til ovozi."""
    raw = (req.text or "").strip()
    if not raw:
        raise HTTPException(status_code=400, detail="Tarjima matni bo'sh bo'lmasin")

    target_lang = (req.target_lang or "auto").strip()
    if target_lang == "auto":
        # Agar o'zbekcha bo'lsa inglizchaga, aks holda o'zbekchaga tarjima qiladi
        detected = detect_language(raw)
        target_lang = "en" if detected == "uz" else "uz"

    gt = await google_translate_async(raw, target_lang=target_lang, source_lang=req.source_lang or "auto")
    if not gt:
        raise HTTPException(status_code=502, detail="Google Translate xizmatiga ulanib bo'lmadi")

    g = (req.child_gender or "").strip().lower()
    is_boy = g in ("male", "boy", "ogil", "o'g'il", "erkak") or (not g and (req.voice or "").lower() == "sardor")
    t_code = gt["target_lang"]
    voice_name = get_voice_for_lang_code(t_code, is_boy=is_boy)
    audio_bytes = await _synthesize_edge_bytes(gt["translated"], voice_name)
    audio_b64 = f"data:audio/mp3;base64,{base64.b64encode(audio_bytes).decode('utf-8')}" if audio_bytes else ""

    return {
        "status": "success",
        "original": raw,
        "translated": gt["translated"],
        "romanization": gt.get("romanization", ""),
        "source_lang": gt["source_lang"],
        "target_lang": t_code,
        "target_name": gt["target_name"],
        "audio_base64": audio_b64,
        "voice_used": voice_name,
        "languages": {k: v[0] for k, v in LANGUAGE_VOICES.items()}
    }


@app.post("/api/voice-chat")
async def voice_chat_endpoint(
    audio_file: Optional[UploadFile] = File(None),
    file: Optional[UploadFile] = File(None),
    language: str = Form("uz-UZ"),
    history: Optional[str] = Form(None),
    voice: Optional[str] = Form(None),
    child_age: Optional[int] = Form(None),
    child_gender: Optional[str] = Form(None)
):
    """Foydalanuvchi ovozli xabarini tinglaydi (STT), AI javob yozadi va o'qib beradi (TTS)."""
    upload = audio_file or file
    if not upload:
        raise HTTPException(status_code=400, detail="Audio fayl yuborilmadi (audio_file yoki file)")

    audio_bytes = await upload.read()
    transcribed = await transcribe_audio_bytes(audio_bytes, lang=language, filename=upload.filename or "voice.webm")

    if not transcribed:
        fallback_msg = "Kechirasiz, ovozingizni aniq eshita olmadim. Mikrofonga yaqinroq gapiring yoki yozib yuboring! 😊"
        voice_name, pitch, rate = resolve_voice_choice(language, voice, child_age=child_age, child_gender=child_gender)
        audio_b64 = await generate_speech_base64(fallback_msg, voice_name, pitch=pitch, rate=rate, primary_lang="uz", child_age=child_age, child_gender=child_gender)
        return {
            "status": "no_speech",
            "transcribed_text": "",
            "transcription": "",
            "text": fallback_msg,
            "response": fallback_msg,
            "audio_base64": audio_b64,
            "model_used": "Alloma STT",
            "google_searched": False,
            "detected_lang": "uz",
            "voice_used": voice_name
        }

    parsed_history = []
    if history:
        try:
            raw_hist = json.loads(history)
            if isinstance(raw_hist, list):
                for h in raw_hist:
                    if isinstance(h, dict) and h.get("role") and h.get("content"):
                        parsed_history.append(ChatMessage(role=h["role"], content=h["content"]))
        except Exception:
            pass

    result = await run_ai_pipeline(
        user_msg=transcribed,
        history=parsed_history,
        language=language,
        requested_voice=voice,
        child_age=child_age,
        child_gender=child_gender
    )
    result["transcribed_text"] = transcribed
    result["transcription"] = transcribed
    return result


@app.get("/", response_class=HTMLResponse)
async def serve_index():
    index_file = os.path.join(os.path.dirname(__file__), "templates", "index.html")
    if os.path.exists(index_file):
        with open(index_file, "r", encoding="utf-8") as f:
            return f.read()
    return "<h1>Bilag'on AI Agent</h1><p>templates/index.html topilmadi</p>"


if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 2001))
    use_reload = os.getenv("UVICORN_RELOAD", "1").strip() == "1"
    print(f"--- Kichik Alloma AI Antigravity ishga tushmoqda: http://localhost:{port} ---")
    uvicorn.run("app:app", host="0.0.0.0", port=port, reload=use_reload)
