import re
import urllib.parse
from typing import Optional, Tuple, Dict
import httpx

# Qo'llab-quvvatlanadigan tillar: (nomi_uz, edge_male_voice, edge_female_voice)
LANGUAGE_VOICES: Dict[str, Tuple[str, str, str]] = {
    "uz": ("O'zbek tili", "uz-UZ-SardorNeural", "uz-UZ-MadinaNeural"),
    "en": ("Ingliz tili", "en-US-AndrewMultilingualNeural", "en-US-AvaMultilingualNeural"),
    "ru": ("Rus tili", "ru-RU-DmitryNeural", "ru-RU-SvetlanaNeural"),
    "ko": ("Koreys tili", "ko-KR-InJoonNeural", "ko-KR-SunHiNeural"),
    "tr": ("Turk tili", "tr-TR-AhmetNeural", "tr-TR-EmelNeural"),
    "ar": ("Arab tili", "ar-SA-HamedNeural", "ar-SA-ZariyahNeural"),
    "de": ("Nemis tili", "de-DE-ConradNeural", "de-DE-KatjaNeural"),
    "fr": ("Fransuz tili", "fr-FR-HenriNeural", "fr-FR-DeniseNeural"),
    "es": ("Ispan tili", "es-ES-AlvaroNeural", "es-ES-ElviraNeural"),
    "it": ("Italyan tili", "it-IT-DiegoNeural", "it-IT-ElsaNeural"),
    "ja": ("Yapon tili", "ja-JP-KeitaNeural", "ja-JP-NanamiNeural"),
    "zh-CN": ("Xitoy tili", "zh-CN-YunxiNeural", "zh-CN-XiaoxiaoNeural"),
    "hi": ("Hind tili", "hi-IN-MadhurNeural", "hi-IN-SwaraNeural"),
    "kk": ("Qozoq tili", "kk-KZ-DauletNeural", "kk-KZ-AigulNeural"),
}

LANG_ALIAS_TO_CODE = {
    "uz": "uz", "uzb": "uz", "uzbek": "uz", "ozbek": "uz", "o'zbek": "uz", "ozbekcha": "uz", "o'zbekcha": "uz", "uzbekcha": "uz",
    "en": "en", "eng": "en", "english": "en", "ingliz": "en", "inglizcha": "en", "inglizchasiga": "en", "inglis": "en",
    "ru": "ru", "rus": "ru", "russian": "ru", "ruscha": "ru", "ruschasiga": "ru", "по-русски": "ru",
    "ko": "ko", "kor": "ko", "korean": "ko", "koreys": "ko", "koreyscha": "ko", "kores": "ko",
    "tr": "tr", "turk": "tr", "turkish": "tr", "turkcha": "tr",
    "ar": "ar", "arab": "ar", "arabic": "ar", "arabcha": "ar",
    "de": "de", "nemis": "de", "german": "de", "nemischa": "de",
    "fr": "fr", "fransuz": "fr", "french": "fr", "fransuzcha": "fr",
    "es": "es", "ispan": "es", "spanish": "es", "ispancha": "es",
    "it": "it", "italyan": "it", "italian": "it", "italyancha": "it",
    "ja": "ja", "yapon": "ja", "japanese": "ja", "yaponcha": "ja",
    "zh": "zh-CN", "zh-cn": "zh-CN", "xitoy": "zh-CN", "chinese": "zh-CN", "xitoycha": "zh-CN",
    "hi": "hi", "hind": "hi", "hindi": "hi", "hindcha": "hi",
    "kk": "kk", "qozoq": "kk", "kazakh": "kk", "qozoqcha": "kk",
}


def get_voice_for_lang_code(lang_code: str, is_boy: bool = False) -> str:
    """Tarjima tiliga mos haqiqiy Neural ovozni qaytaradi."""
    meta = LANGUAGE_VOICES.get(lang_code) or LANGUAGE_VOICES.get(lang_code.split("-")[0])
    if meta:
        return meta[1] if is_boy else meta[2]
    return "en-US-AndrewMultilingualNeural" if is_boy else "en-US-AvaMultilingualNeural"


def _looks_uzbek(text: str) -> bool:
    t = text.lower()
    if re.search(r"(?:o'|g'|sh|ch|salom|qanday|nima|yaxshi|maktab|olma|kitob|do'st|dost|rahmat|men|sen|biz|siz|boraman|kelaman)", t):
        return True
    return False


async def google_translate_async(text: str, target_lang: str = "uz", source_lang: str = "auto") -> Optional[dict]:
    """Google Translate API orqali istalgan tilga aniq tarjima va talaffuz (romanization) oladi."""
    clean = (text or "").strip()
    if not clean:
        return None

    tl = LANG_ALIAS_TO_CODE.get((target_lang or "uz").lower(), target_lang or "uz")
    sl = LANG_ALIAS_TO_CODE.get((source_lang or "auto").lower(), source_lang or "auto")

    async def _call(s_lang: str, t_lang: str) -> Optional[dict]:
        url = (
            f"https://translate.googleapis.com/translate_a/single"
            f"?client=gtx&sl={urllib.parse.quote(s_lang)}&tl={urllib.parse.quote(t_lang)}"
            f"&dt=t&dt=rm&q={urllib.parse.quote(clean)}"
        )
        try:
            async with httpx.AsyncClient(timeout=8.0) as client:
                r = await client.get(url, headers={"User-Agent": "Mozilla/5.0"})
                if r.status_code != 200:
                    return None
                data = r.json()
                translated_parts = []
                roman_parts = []
                if isinstance(data, list) and data and isinstance(data[0], list):
                    for item in data[0]:
                        if isinstance(item, list):
                            if item[0]:
                                translated_parts.append(str(item[0]))
                            elif len(item) >= 3 and item[2]:
                                roman_parts.append(str(item[2]))
                            elif len(item) >= 4 and item[3]:
                                roman_parts.append(str(item[3]))
                detected_src = data[2] if isinstance(data, list) and len(data) > 2 and isinstance(data[2], str) else s_lang
                translated = "".join(translated_parts).strip()
                romanization = " ".join(roman_parts).strip()
                if translated:
                    return {
                        "translated": translated,
                        "romanization": romanization,
                        "source_lang": detected_src,
                        "target_lang": t_lang,
                        "target_name": (LANGUAGE_VOICES.get(t_lang) or (t_lang,))[0],
                    }
        except Exception as e:
            print(f"[Google Translate Error]: {e}")
        return None

    res = await _call(sl, tl)
    # Agar sl=auto o'zbekcha matnni o'zgartirmay qaytarsa, sl=uz bilan qayta urinib ko'ramiz
    if sl == "auto" and tl != "uz":
        if (not res or res["translated"].lower() == clean.lower()) and _looks_uzbek(clean):
            uz_res = await _call("uz", tl)
            if uz_res and uz_res["translated"].lower() != clean.lower():
                return uz_res
    return res


def parse_natural_translation_query(message: str) -> Tuple[Optional[str], Optional[str]]:
    """
    Tabiiy tarjima savollarini ajratadi:
    - "what uzb tilida qanday bo'ladi?" -> ("what", "uz")
    - "olma inglizcha nima?" -> ("olma", "en")
    - "salom koreys tilida qanday?" -> ("salom", "ko")
    - "tarjima qil: how are you" -> ("how are you", "uz")
    """
    raw = (message or "").strip()
    if not raw or len(raw) > 300:
        return None, None
    lower = raw.lower()

    # 1. "<matn> <til> [tilida|tilda|tiliga] qanday/nima..."
    lang_keys = "|".join(sorted((re.escape(k) for k in LANG_ALIAS_TO_CODE.keys() if len(k) >= 3), key=len, reverse=True))
    m1 = re.match(
        rf'^(.+?)\s+({lang_keys})(?:\s+tilida|\s+tilda|\s+tiliga|\s+tiliga\s+tarjima|\s+chasiga)?\s*(?:qanday\s+bo[\'\`‘ʼ]?ladi|qanaqa\s+bo[\'\`‘ʼ]?ladi|qanday\s+deyiladi|nima\s+deyiladi|nima\s+degani|nima|qanday|tarjima\s*qil|tarjimasi)\s*[?!.]*$',
        lower
    )
    if m1:
        phrase_start = m1.group(1).strip(" \"'«»:-")
        # Asl registrdagi matnni olish
        orig_phrase = raw[:len(m1.group(1))].strip(" \"'«»:-")
        orig_phrase = re.sub(r'\b(so[\'\`‘ʼ]?zi|gapi)\s*$', '', orig_phrase, flags=re.IGNORECASE).strip()
        target_code = LANG_ALIAS_TO_CODE.get(m1.group(2).lower())
        if orig_phrase and target_code and len(orig_phrase.split()) <= 12:
            return orig_phrase, target_code

    # 2. "how do you say <phrase> in <lang>?"
    m2 = re.match(rf'^(?:how\s+do\s+you\s+say|translate)\s+["\']?(.+?)["\']?\s+(?:in|into|to)\s+({lang_keys})[?!.]*$', lower)
    if m2:
        target_code = LANG_ALIAS_TO_CODE.get(m2.group(2).lower())
        if target_code:
            return m2.group(1).strip(), target_code

    # 3. "tarjima qil: <phrase>" yoki "<til> ga tarjima qil: <phrase>"
    m3 = re.match(rf'^(?:({lang_keys})(?:\s+tiliga|\s+ga)?\s+)?tarjima(?:\s+qil|\s+qilib\s+ber)?\s*[:\-]\s*(.+)$', raw, flags=re.IGNORECASE)
    if m3:
        t_code = LANG_ALIAS_TO_CODE.get((m3.group(1) or "").lower(), "uz")
        phrase = m3.group(2).strip()
        if phrase:
            return phrase, t_code

    return None, None
