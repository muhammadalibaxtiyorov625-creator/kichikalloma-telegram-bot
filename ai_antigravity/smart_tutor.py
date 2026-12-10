import re
import random

# Ingliz tili lug'ati (Bolalar uchun talaffuz va ma'nosi bilan)
ENGLISH_DICTIONARY = {
    "olma": ("Apple", "eppl", "Mevali daraxt mevasi"),
    "kitob": ("Book", "buk", "O'qish uchun vosita"),
    "mushuk": ("Cat", "ket", "Miyovlaydigan uy hayvoni"),
    "kuchuk": ("Dog", "dog", "Vafodor uy hayvoni"),
    "it": ("Dog", "dog", "Vafodor uy hayvoni"),
    "quyosh": ("Sun", "san", "Osmondagi issiq yulduz"),
    "oy": ("Moon", "mun", "Tungi osmon chirog'i"),
    "suv": ("Water", "voter", "Hayot manbai bo'lgan ichimlik"),
    "non": ("Bread", "bred", "Dasturxonimiz ko'rki"),
    "maktab": ("School", "skul", "Bilim maskani"),
    "qalam": ("Pencil", "pensil", "Yozish va chizish quroli"),
    "ruchka": ("Pen", "pen", "Yozish vositasi"),
    "daraxt": ("Tree", "tri", "Yashil tabiat ko'rki"),
    "gul": ("Flower", "flauer", "Chiroyli xushbo'y o'simlik"),
    "qush": ("Bird", "byord", "Osmonda uchuvchi jonivor"),
    "baliq": ("Fish", "fish", "Suvda suzuvchi jonivor"),
    "mashina": ("Car", "kar", "Transport vositasi"),
    "samolyot": ("Airplane", "eyrpleyn", "Osmonda uchuvchi transport"),
    "uy": ("House", "xaus", "Yashash joyimiz"),
    "ona": ("Mother", "mazer", "Eng mehribon inson"),
    "ota": ("Father", "fazer", "Oila tayanchi"),
    "aka": ("Brother", "brazer", "Do'st va jigar"),
    "uka": ("Brother", "brazer", "Kichik do'st va jigar"),
    "opa": ("Sister", "sister", "Mehribon qiz bola jigar"),
    "singil": ("Sister", "sister", "Kichik mehribon jigar"),
    "dost": ("Friend", "frend", "Qadrdon o'rtoq"),
    "do'st": ("Friend", "frend", "Qadrdon o'rtoq"),
    "salom": ("Hello", "hello", "Salomlashish so'zi"),
    "xayr": ("Goodbye", "gudbay", "Xayrlashish so'zi"),
    "rahmat": ("Thank you", "senk yu", "Minnatdorchilik so'zi"),
    "qizil": ("Red", "red", "Rang"),
    "yashil": ("Green", "grin", "Rang"),
    "kok": ("Blue", "blu", "Rang"),
    "ko'k": ("Blue", "blu", "Rang"),
    "sariq": ("Yellow", "yellou", "Rang"),
    "oq": ("White", "vayt", "Rang"),
    "qora": ("Black", "blek", "Rang"),
    "bir": ("One", "van", "1 soni"),
    "ikki": ("Two", "tu", "2 soni"),
    "uch": ("Three", "sri", "3 soni"),
    "tort": ("Four", "for", "4 soni"),
    "to'rt": ("Four", "for", "4 soni"),
    "besh": ("Five", "fayv", "5 soni"),
    "olti": ("Six", "siks", "6 soni"),
    "yetti": ("Seven", "seven", "7 soni"),
    "sakkiz": ("Eight", "eyt", "8 soni"),
    "toqqiz": ("Nine", "nayn", "9 soni"),
    "to'qqiz": ("Nine", "nayn", "9 soni"),
    "on": ("Ten", "ten", "10 soni"),
    "o'n": ("Ten", "ten", "10 soni"),
    "yulduz": ("Star", "star", "Koinotdagi jilvalanuvchi chiroq"),
    "sher": ("Lion", "layon", "Hayvonlar shohi"),
    "ayiq": ("Bear", "ber", "O'rmon polvoni"),
    "fil": ("Elephant", "elefant", "Eng ulkan quruqlik jonivori"),
    "sut": ("Milk", "milk", "Foydali oq ichimlik"),
    "choy": ("Tea", "ti", "Issiq ichimlik"),
    "sichqon": ("Mouse", "maus", "Kichkina chaqqon jonivor")
}


def _clean_str(s: str) -> str:
    return s.lower().replace("'", "").replace("‘", "").replace("’", "").replace("`", "").strip()


# O'zbek soni so'zlari va raqam moslashtiruvchi
UZ_NUMBER_WORDS = {
    'nol': 0, 'bir': 1, 'ikki': 2, 'uch': 3, 'tort': 4, 'besh': 5,
    'olti': 6, 'yetti': 7, 'sakkiz': 8, 'toqqiz': 9,
    'on': 10, 'yigirma': 20, 'ottiz': 30, 'qirq': 40,
    'ellik': 50, 'oltmish': 60, 'yetmish': 70, 'sakson': 80, 'toqson': 90,
    'yuz': 100, 'ming': 1000,
}

def _words_to_nums(text):
    """O'zbek soni so'zlarini raqamga aylantiradi.
    O'zbek kelishik qo'shimchalarini ham hisobga oladi: 'ikkini' -> '2', 'beshga' -> '5'
    """
    result = text
    for word, num in sorted(UZ_NUMBER_WORDS.items(), key=lambda x: -len(x[0])):
        # O'zbek kelishik qo'shimchalari: ni, ga, da, dan, ning, ta, lar, cha, dek, day
        pattern = re.escape(word) + r'(?:ning|lardan|larni|larga|lardan|lardan|lar|ni|ga|da|dan|ta|cha|dek|day)?'
        result = re.sub(pattern, str(num), result, flags=re.IGNORECASE)
    return result

def is_math_question(text):
    """Matematik savol ekanligini aniqlaydi (so'z yoki raqam bilan yozilgan)."""
    t = text.lower()
    math_kw = ['qoshsa', 'qoshib', 'yigindisi', 'ayirsa', 'ayiruv', 'kopaytirsa', 'bolsa', 'bolish', 'kvadrat',
                'necha', 'qancha', 'hisobla', 'plus', 'minus', 'marta', 'taqsim', 'bulin', 'qosh', 'qo\'sh']
    has_op = any(op in text for op in ['+', '-', '*', '/', ':', 'x']) and bool(re.search(r'\d', text))
    has_digits_op = bool(re.search(r'\d+\s*[+\-*/:]\s*\d+', text))
    has_word_math = any(w in t for w in UZ_NUMBER_WORDS if len(w) >= 3) and any(k in t for k in math_kw)
    return has_op or has_digits_op or has_word_math


def solve_math(text: str):
    """Matematik ifodalarni 100% aniqlik bilan hisoblaydi va Sokratik tushuntiradi."""
    # So'z bilan yozilgan raqamlarni raqamga o'girish: "ikki" -> "2"
    text = _words_to_nums(text)
    # 1. To'g'ridan-to'g'ri amallar: 15 + 27, 8 * 9, 100 - 35, 36 / 6
    clean = text.replace("x", "*").replace("X", "*").replace("×", "*").replace("÷", "/")
    

    # Ikkita raqam + qoshsa/qo'shsa: '2 2 qoshsa'
    m_two_plus = re.search(r'(\d+)\s+(\d+)\s*(?:qoshsa|qoshib|ga\s*qosh)', text, re.IGNORECASE)
    if m_two_plus:
        n1, n2 = int(m_two_plus.group(1)), int(m_two_plus.group(2))
        ans = n1 + n2
        return (
            f"{n1} ga {n2} ni qo'shganda {ans} bo'ladi! "
            f"Tasavvur qil, {n1} ta olmang bor edi, unga yana {n2} ta qo'shildi va jami {ans} ta bo'ldi. "
            f"Barakalla!"
        )

    # N marta N (ko'paytirish so'z bilan): '3 marta 5'
    m_marta = re.search(r'(\d+)\s*marta\s*(\d+)', text, re.IGNORECASE)
    if m_marta:
        n1, n2 = int(m_marta.group(1)), int(m_marta.group(2))
        ans = n1 * n2
        return (
            f"{n1} marta {n2} hisoblasak {ans} bo'ladi! "
            f"Ya'ni {n1} ni {n2} ga ko'paytirsak {ans} chiqadi. Matematika ajoyib!"
        )

    # Masalan: 15 ga 27 ni qo'shsa / qo'shuv / plus / +
    pattern_plus = re.search(r'(\d+)\s*(?:\+|\s*qo[\'\`‘ʼ]?shuv|\s*ga\s*(\d+)\s*ni\s*qo[\'\`‘ʼ]?shsa|\s*bilan|\s*plus)\s*(\d*)', text)
    if pattern_plus:
        groups = [g for g in pattern_plus.groups() if g and g.isdigit()]
        if len(groups) >= 2:
            n1, n2 = int(groups[0]), int(groups[1])
            ans = n1 + n2
            return (
                f"{n1} ga {n2} ni qo'shganda {ans} bo'ladi! "
                f"Buni hisoblash juda oson: tasavvur qil, avval {n1} ta olmang bor edi, unga yana {n2} ta qo'shildi va jami {ans} ta bo'ldi. "
                f"Barakalla, hisob-kitobing juda to'g'ri!"
            )

    # Ayirish: 50 dan 18 ni ayirsa / ayiruv / minus / -
    pattern_minus = re.search(r'(\d+)\s*(?:\-|\s*ayiruv|\s*dan\s*(\d+)\s*ni\s*ayirsa|\s*minus)\s*(\d*)', text)
    if pattern_minus:
        groups = [g for g in pattern_minus.groups() if g and g.isdigit()]
        if len(groups) >= 2:
            n1, n2 = int(groups[0]), int(groups[1])
            ans = n1 - n2
            return (
                f"{n1} dan {n2} ni ayirsak {ans} qoladi! "
                f"Masalan: likopchada {n1} ta konfet bor edi, {n2} tasini do'stlaringga ulashding va o'zingda {ans} ta qoldi. "
                f"Ajoyib topding, aqlligim!"
            )

    # Ko'paytirish: 7 ni 8 ga ko'paytirsa / ko'paytiruv / * / x
    pattern_mult = re.search(r'(\d+)\s*(?:\*|x|\s*ko[\'\`‘ʼ]?paytiruv|\s*ni\s*(\d+)\s*ga\s*ko[\'\`‘ʼ]?paytirsa)\s*(\d*)', text)
    if pattern_mult:
        groups = [g for g in pattern_mult.groups() if g and g.isdigit()]
        if len(groups) >= 2:
            n1, n2 = int(groups[0]), int(groups[1])
            ans = n1 * n2
            return (
                f"{n1} ni {n2} ga ko'paytirsak {ans} bo'ladi! "
                f"Bu degani {n1} sonini {n2} marta o'ziga qo'shish demakdir. Matematikani ajoyib bilarkansan, qoyil!"
            )

    # Bo'lish: 36 ni 6 ga bo'lsa / bo'luv / : / /
    pattern_div = re.search(r'(\d+)\s*(?:\/|\:|\s*bo[\'\`‘ʼ]?luv|\s*ni\s*(\d+)\s*ga\s*bo[\'\`‘ʼ]?lsa)\s*(\d*)', text)
    if pattern_div:
        groups = [g for g in pattern_div.groups() if g and g.isdigit()]
        if len(groups) >= 2:
            n1, n2 = int(groups[0]), int(groups[1])
            if n2 != 0:
                if n1 % n2 == 0:
                    ans = n1 // n2
                else:
                    ans = round(n1 / n2, 2)
                return (
                    f"{n1} ni {n2} ga bo'lsak {ans} bo'ladi! "
                    f"Tasavvur qil, {n1} ta olmani {n2} ta do'stingga teng taqsimlab bersang, har biriga {ans} tadan tegadi. Juda aqllisan!"
                )

    # Kvadrat yoki daraja
    pattern_sq = re.search(r'(\d+)\s*ning\s*kvadrati', text)
    if pattern_sq:
        n = int(pattern_sq.group(1))
        return f"{n} ning kvadrati {n * n} bo'ladi! Ya'ni {n} ni {n} ga ko'paytirsak {n * n} chiqadi!"

    return None


def solve_english(text: str):
    """Ingliz tilidagi so'zlar va iboralarni o'rgatuvchi qism."""
    clean_t = _clean_str(text)

    # "olma inglizchasiga nima", "kitob in english", "mushuk inglizcha nima degani"
    if "ingliz" in clean_t or "english" in clean_t or "tarjima" in clean_t:
        for uz_word, (en_word, pron, desc) in ENGLISH_DICTIONARY.items():
            if uz_word in clean_t:
                return (
                    f"{uz_word.capitalize()} ingliz tilida \"{en_word}\" bo'ladi! "
                    f"Uning talaffuzi: \"{pron}\". "
                    f"Qani, sen ham bir marotaba qaytarib ko'r-chi: {en_word}! Barakalla, juda chiroyli aytding!"
                )
        return (
            "Ingliz tilini o'rganish juda qiziq! Masalan, 'Salom' inglizchasida 'Hello' deyiladi, "
            "'Rahmat' esa 'Thank you'. Qaysi so'zni bilishni xohlaysan? Aytib beraman!"
        )

    # To'g'ridan-to'g'ri inglizcha salomlashish
    if any(w in clean_t.split() for w in ["hello", "hi", "hey"]):
        return "Hello my wonderful little friend! I am Bilagon, your smart companion. How are you doing today? Let's have fun together!"

    if "how are you" in clean_t:
        return "I am doing fantastic, thank you! Learning new things with you makes me so happy. How are you today?"

    if "what is your name" in clean_t:
        return "My name is Bilagon! I love exploring science, math, and languages with clever kids like you! What is your name?"

    return None


def generate_socratic_response(message: str, language: str = "uz-UZ") -> str:
    raw_text = (message or "").strip()
    text = raw_text.lower()
    clean_t = _clean_str(text)
    lang = (language or "uz").lower()

    if "ru" in lang:
        return _handle_russian(text)
    elif "en" in lang:
        return _handle_english(text)

    # 1. Matematika (100% aniq hisoblash)
    math_res = solve_math(text)
    if math_res:
        return math_res

    # 2. Ingliz tili
    en_res = solve_english(text)
    if en_res:
        return en_res

    # 3. Salomlashish va oddiy do'stona hol-ahvol so'rash
    # "qalesan", "qalaysan", "qalesz", "ishlar qalay", "kayfiyat qalay"
    if any(w in clean_t for w in ["qalesan", "qalaysan", "qalesz", "qalay", "ishlar qalay", "kayfiyat qalay", "nima gap"]):
        replies = [
            "Salom, qadrdon do'stim! Rahmat, men a'lo darajadaman, sening ovozingni eshitib yanada xursand bo'ldim! O'zing qalaysan? Bugun kayfiyating a'lomi?",
            "Vaalaykum assalom! Men juda yaxshiman, yangi bilimlarni o'rganishga shay turibman! Sening ishlaring qalay, bugun nimalar qilding?",
            "Salom do'stginam! Rahmat, kayfiyatim zo'r! O'zing qalaysan? Bugun birga qanday sirlarni ochamiz?"
        ]
        return random.choice(replies)

    # "salom", "assalomu alaykum"
    if any(w in clean_t for w in ["salom", "assalomu alaykum", "salomaleykum", "assalom"]):
        replies = [
            "Assalomu alaykum, mening aqlli do'stim! Seni ko'rganimdan juda ham baxtiyorman. Qani, bugun qaysi mavzuda suhbatlashamiz?",
            "Salom, zukko bolajonim! Xush kelibsan! Bugun maktab yoki bog'chada qiziq voqealar bo'ldimi? Menga so'zlab ber-chi!",
            "Salom, quvnoq do'stim! Keling, birga qiziqarli topishmoqlar yechamiz yoki matematikani o'rganamiz!"
        ]
        return random.choice(replies)

    # "nima qilyapsan", "nima qivosan"
    if any(w in clean_t for w in ["nima qilyapsan", "nima qivosan", "nima qilayapsan"]):
        return "Men sen bilan suhbatlashib, eng qiziq savollaringga javob berishga tayyorlanib turibman! Sen-chi, hozir nima bilan bandsan, do'stim?"

    # "charchamadingmi", "uxlamadingmi"
    if any(w in clean_t for w in ["charchamadingmi", "charchadingmi", "uxlamadingmi"]):
        return "Yo'q, men robot do'stingman, hech qachon charchamayman! Sen bilan suhbatlashish menga doim katta quvonch bag'ishlaydi!"

    # "isming nima", "sen kimsan"
    if any(w in clean_t for w in ["isming nima", "kimsan", "isming"]):
        return "Mening ismim Bilag'on! Men matematika, ingliz tili, tabiat va koinot sirlarini biladigan aqlli ustoz-do'stman. Sening isming nima, zukko bolajonim?"

    # "yoshing nechida", "necha yoshdasan"
    if any(w in clean_t for w in ["yoshing", "necha yosh"]):
        return "Men yosh bolalar bilan tengdosh, har doim quvnoq va bilimga intiluvchan sehrli AI do'stman! Sening yoshing nechida?"

    # "rahmat", "raxmat", "tashakkur"
    if any(w in clean_t for w in ["rahmat", "raxmat", "tashakkur"]):
        return "Arzimaydi, mening bilimdon do'stim! Sen bilan muloqot qilish men uchun katta zavq. Yana qanday savoling bor?"

    # "zerikdim"
    if "zerik" in clean_t:
        return "Keling, zerikishni darhol haydab chiqaramiz! Senga bir qiziq topishmoq aytaymi: 'Kunduzi uxlaydi, kechasi yonadi, osmonda mitti chiroq bo'ladi'. Bu nima? Qani, top-chi!"

    # 4. Tabiat va Koinot
    if "osmon" in clean_t and ("kok" in clean_t or "ko'k" in clean_t or "nega" in clean_t):
        return (
            "Quyosh nuri aslida kamalakning barcha 7 xil rangini o'zida saqlaydi! "
            "Lekin havomizdagi ko'rinmas zarrachalar ko'k rangni boshqa ranglarga qaraganda har tomonga ko'proq tarqatadi. "
            "Shuning uchun ko'zimizga osmon musaffo ko'k bo'lib ko'rinadi! Qiziq-a?"
        )

    if "yomgir" in clean_t or "yomg'ir" in clean_t or "bulut" in clean_t:
        return (
            "Quyosh daryo va ko'llardagi suvni qizdirganda, suv ko'rinmas bug'ga aylanib yuqoriga ko'tariladi. "
            "Osmonda ular to'planib bulut hosil qiladi va og'irlashgach, yerga shirin tomchilar bo'lib yog'adi! "
            "Sen yomg'irdan keyin kamalak ko'rganmisan?"
        )

    if "quyosh" in clean_t:
        return (
            "Quyosh — bizning eng yaqin va ulkan yulduzimiz! U butun olamga yorug'lik va iliqlik ulashadi. "
            "Agar quyosh bo'lmasa, yer yuzida barcha narsa muzlab qolardi. Oftobda sayr qilishni yaxshi ko'rasanmi?"
        )

    # 5. Hayvonlar
    if "mushuk" in clean_t:
        return (
            "Mushuklar aslida bir-biri bilan emas, ko'pincha aynan biz insonlar bilan mehrlashish va erkalanish uchun miyovlaydi! "
            "Ularning xirillashi esa o'zlarini xavfsiz va baxtiyor his qilayotganini bildiradi. Sening mushuging bormi?"
        )

    if "it" in clean_t or "kuchuk" in clean_t:
        return (
            "Kuchuklar juda vafodor va aqlli jonivorlardir! Ular do'stlarini ko'rganda quvonchdan dumini likillatadi va xonadonni qo'riqlaydi. "
            "Senga kuchuklar yoqadimi?"
        )

    # 6. Gigiyena va Sog'lom turmush
    if "tish" in clean_t:
        return (
            "Har safar ovqatdan keyin tishlarimizda mitti mikroblar yashirinib oladi. "
            "Cho'tka bilan tozalaganimizda, ular qochib ketadi va tishlaring xuddi yulduzdek yaltirab turadi! "
            "Tishingni ertalab va kechqurun yuvishni unutmaysanmi?"
        )

    if "uxla" in clean_t or "uyqu" in clean_t:
        return (
            "Uxlaganimizda tanamiz dam oladi, miyamiz kunduzi o'rgangan bilimlarni tartibga soladi va bo'yimiz tezroq o'sadi! "
            "Sen bugun qanday shirin tushlar ko'rishni xohlaysan?"
        )

    # 7. Umumiy ochiq qiziqarli Sokratik javoblar
    fallbacks = [
        f"Voy, qanday ajoyib va qiziq fikr! Sening topqirliging menga juda yoqadi. Bu haqda yana nimalarni bilasan? Menga ham o'rgat-chi!",
        f"Ajoyib savol! Keling, buni birgalikda o'rganamiz. Seningcha, buni qanday qilib osonroq tushunish mumkin? Fikringni ayt-chi!",
        f"Zukkoligingga qoyilman! Sen bilan yangi sirlarni kashf qilish juda maroqli. Yana qanday qiziqarli savollaring bor?"
    ]
    return random.choice(fallbacks)


def _handle_russian(text: str) -> str:
    clean = _clean_str(text)
    if any(w in clean for w in ["привет", "здравствуй", "салют"]):
        return "Привет, мой маленький друг! Я Билагон. Я обожаю решать задачи и открывать тайны мира вместе с тобой! О чем ты хочешь узнать?"
    if any(w in clean for w in ["как дела", "как ты"]):
        return "Спасибо, у меня все отлично, я полон энергии! А у тебя как настроение? Давай займемся математикой или английским!"
    math_res = solve_math(text)
    if math_res:
        return math_res
    return "Какой интересный вопрос! Давай поразмышляем вместе. А как ты сам думаешь, почему так происходит?"


def _handle_english(text: str) -> str:
    clean = _clean_str(text)
    if any(w in clean.split() for w in ["hello", "hi", "hey"]):
        return "Hello my wonderful little friend! I am Bilagon, your smart companion. How are you doing today? What shall we learn?"
    if "how are you" in clean:
        return "I am doing amazing, thank you for asking! Ready to solve math and explore science with you! How are you?"
    math_res = solve_math(text)
    if math_res:
        return math_res
    return "What a wonderful question! You are so curious and smart. What do you think the answer could be? Let's explore together!"
