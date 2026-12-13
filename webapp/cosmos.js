/* ==================== KICHIK ALLOMA — 8 SAYYORA, DO'KON, KUTUBXONA, TARJIMA KARTOCHKASI ==================== */

const COSMOS_STORAGE = {
  COINS: "alloma_coins",
  OWNED: "alloma_owned_items",
  EQUIPPED: "alloma_equipped_items",
  SAVED_WORDS: "alloma_saved_words",
  COMPLETED_LESSONS: "alloma_completed_lessons",
  COMPLETED_BOOKS: "alloma_completed_books",
  THEME: "alloma_theme",
  MOOD_EMOJIS: "alloma_custom_moods",
  MOOD_LOG: "alloma_mood_log"
};

let currentViewId = "hubView";
let handsFreeMode = false;

function getCoins() {
  const raw = localStorage.getItem(COSMOS_STORAGE.COINS);
  if (raw === null) {
    localStorage.setItem(COSMOS_STORAGE.COINS, "120");
    return 120;
  }
  return Math.max(0, parseInt(raw, 10) || 0);
}

function setCoins(val) {
  const n = Math.max(0, parseInt(val, 10) || 0);
  localStorage.setItem(COSMOS_STORAGE.COINS, String(n));
  const pill = document.getElementById("coinPillLabel");
  if (pill) pill.textContent = `🪙 ${n}`;
  const hubCoin = document.getElementById("hubCoinBadge");
  if (hubCoin) hubCoin.textContent = `🪙 ${n} Gold Coin`;
}

function addCoins(amount, reason = "") {
  const next = getCoins() + amount;
  setCoins(next);
  if (typeof playMagicSound === "function") playMagicSound("select");
  if (reason) showCosmosToast(`+${amount} 🪙 Gold Coin! ${reason}`);
}

function showCosmosToast(msg) {
  let toast = document.getElementById("cosmosToast");
  if (!toast) {
    toast = document.createElement("div");
    toast.id = "cosmosToast";
    toast.style.cssText =
      "position:fixed;top:64px;left:50%;transform:translateX(-50%);z-index:10050;" +
      "background:linear-gradient(135deg,#f59e0b,#d97706);color:#fff;font-size:13px;" +
      "font-weight:800;padding:9px 16px;border-radius:18px;box-shadow:0 8px 24px rgba(0,0,0,0.22);" +
      "pointer-events:none;transition:opacity .25s ease;max-width:90%;text-align:center;";
    document.body.appendChild(toast);
  }
  toast.textContent = msg;
  toast.style.opacity = "1";
  clearTimeout(toast._t);
  toast._t = setTimeout(() => { toast.style.opacity = "0"; }, 2600);
}

/* ==================== #18 TUNGI REJIM (DARK MODE) ==================== */
function applyTheme(dark) {
  document.body.classList.toggle("dark-mode", dark);
  localStorage.setItem(COSMOS_STORAGE.THEME, dark ? "dark" : "light");
  const btn = document.getElementById("themeToggleBtn");
  if (btn) btn.textContent = dark ? "☀️" : "🌙";
  if (window.Telegram?.WebApp) {
    try {
      window.Telegram.WebApp.setHeaderColor(dark ? "#0f172a" : "#ffffff");
      window.Telegram.WebApp.setBackgroundColor(dark ? "#0b1120" : "#fffdf5");
    } catch (e) {}
  }
}

function toggleTheme() {
  if (typeof playMagicSound === "function") playMagicSound("tap");
  applyTheme(!document.body.classList.contains("dark-mode"));
}

/* ==================== #16 YOSH & JINSGA MOS JONLI AVATAR + VENERA KIYIMLARI ==================== */
const STORE_ITEMS = [
  { id: "helmet_sun", slot: "hat", name: "Quyosh Shlemi", price: 60, icon: "🪖", desc: "Yaltiroq kosmonavt bosh kiyimi" },
  { id: "crown_star", slot: "hat", name: "Alloma Toji", price: 110, icon: "👑", desc: "Eng zukko kichik allomalar toji" },
  { id: "hat_wizard", slot: "hat", name: "Sehrgar Shlyapasi", price: 90, icon: "🎩", desc: "Yulduzli bilim shlyapasi" },
  { id: "suit_gold", slot: "suit", name: "Oltin Skafandr", price: 80, icon: "🦺", desc: "Kosmik sayohat uchun maxsus kiyim" },
  { id: "suit_hero", slot: "suit", name: "Yulduzli Plash", price: 100, icon: "🦸", desc: "Super kashfiyotchi plashi" },
  { id: "suit_lab", slot: "suit", name: "Olim Xalati", price: 70, icon: "🥼", desc: "Kichik olimlar uchun oq xalat" },
  { id: "acc_glasses", slot: "acc", name: "Quyosh Ko‘zoynagi", price: 50, icon: "🕶️", desc: "Zamonaviy kosmik ko‘zoynak" },
  { id: "acc_rocket", slot: "acc", name: "Raketa Qanoti", price: 140, icon: "🚀", desc: "Marsga uchuvchi raketa ryukzagi" }
];

function getOwnedItems() {
  try { return JSON.parse(localStorage.getItem(COSMOS_STORAGE.OWNED) || "[]"); } catch (e) { return []; }
}
function getEquippedItems() {
  try { return JSON.parse(localStorage.getItem(COSMOS_STORAGE.EQUIPPED) || "{}"); } catch (e) { return {}; }
}

function buildAvatarSvg(gender, age, equipped) {
  const isGirl = gender === "female";
  const eq = equipped || getEquippedItems();
  const suitColor =
    eq.suit === "suit_gold" ? "#f59e0b" :
    eq.suit === "suit_hero" ? "#ef4444" :
    eq.suit === "suit_lab" ? "#f8fafc" :
    (isGirl ? "#ec4899" : "#2563eb");

  const capeSvg = eq.suit === "suit_hero"
    ? `<path d="M18 52 L8 82 L64 82 L54 52 Z" fill="#dc2626" opacity="0.9"/>`
    : "";
  const rocketSvg = eq.acc === "acc_rocket"
    ? `<rect x="4" y="46" width="11" height="24" rx="5" fill="#94a3b8" stroke="#334155" stroke-width="1.5"/>
       <polygon points="4,70 15,70 9.5,79" fill="#f97316"/>`
    : "";
  const hairSvg = isGirl
    ? `<path d="M19 32 Q18 12 36 12 Q54 12 53 32 Q58 42 52 48 L48 44 Q49 26 36 22 Q23 26 24 44 L20 48 Q14 42 19 32 Z" fill="#451a03"/>`
    : `<path d="M21 28 Q23 13 36 13 Q49 13 51 28 Q44 21 36 22 Q28 21 21 28 Z" fill="#1e293b"/>`;
  const hatSvg =
    eq.hat === "crown_star" ? `<polygon points="24,16 27,6 32,12 36,4 40,12 45,6 48,16" fill="#fbbf24" stroke="#b45309" stroke-width="1.5"/>` :
    eq.hat === "helmet_sun" ? `<circle cx="36" cy="31" r="21" fill="none" stroke="#38bdf8" stroke-width="3" opacity="0.85"/><circle cx="52" cy="18" r="3" fill="#fef08a"/>` :
    eq.hat === "hat_wizard" ? `<polygon points="22,18 36,1 50,18" fill="#6366f1" stroke="#312e81" stroke-width="1.5"/><rect x="17" y="16" width="38" height="5" rx="2.5" fill="#4f46e5"/>` :
    "";
  const glassesSvg = eq.acc === "acc_glasses"
    ? `<rect x="24" y="27" width="10" height="7" rx="2.5" fill="#0f172a"/><rect x="38" y="27" width="10" height="7" rx="2.5" fill="#0f172a"/><line x1="34" y1="30" x2="38" y2="30" stroke="#0f172a" stroke-width="2"/>`
    : `<circle cx="30" cy="30" r="2.3" fill="#1e293b"/><circle cx="42" cy="30" r="2.3" fill="#1e293b"/>`;

  return `
    <svg viewBox="0 0 72 82" xmlns="http://www.w3.org/2000/svg">
      ${capeSvg}
      ${rocketSvg}
      <rect x="20" y="48" width="32" height="28" rx="12" fill="${suitColor}" stroke="#ffffff" stroke-width="2"/>
      <circle cx="36" cy="60" r="6" fill="#fde047"/>
      <text x="36" y="63" text-anchor="middle" font-size="8" font-weight="900" fill="#78350f">${age || 8}</text>
      <circle cx="36" cy="31" r="15" fill="#fed7aa" stroke="#fdba74" stroke-width="1.5"/>
      ${hairSvg}
      ${glassesSvg}
      <path d="M31 37 Q36 42 41 37" fill="none" stroke="#991b1b" stroke-width="2" stroke-linecap="round"/>
      ${hatSvg}
    </svg>`;
}

function refreshAvatarAndProfile() {
  const age = (typeof selectedChildAge !== "undefined" && selectedChildAge) ? selectedChildAge : 8;
  const gender = (typeof selectedChildGender !== "undefined" && selectedChildGender) ? selectedChildGender : "male";
  const stage = document.getElementById("hubAvatarStage");
  if (stage) stage.innerHTML = buildAvatarSvg(gender, age, getEquippedItems());
  const title = document.getElementById("hubHeroTitle");
  if (title) {
    title.textContent = gender === "female" ? `Salom, zukko malikam (${age} yosh)! 🌟` : `Salom, polvon allomam (${age} yosh)! 🚀`;
  }
  const eqCount = Object.keys(getEquippedItems()).length;
  const eqBadge = document.getElementById("hubOutfitBadge");
  if (eqBadge) eqBadge.textContent = eqCount > 0 ? `👕 ${eqCount} ta kiyim kiyilgan` : "🛍️ Venerada kiyim tanlang";
  setCoins(getCoins());
}

/* ==================== KO'RINISHLARNI ALMASHTIRISH (HUB <-> SAYYORA <-> CHAT) ==================== */
function openAppView(viewId) {
  if (typeof playMagicSound === "function") playMagicSound("open");
  currentViewId = viewId;
  document.querySelectorAll(".app-view").forEach(v => v.classList.remove("active"));
  const el = document.getElementById(viewId);
  if (el) el.classList.add("active");

  if (viewId === "hubView") refreshAvatarAndProfile();
  if (viewId === "veneraView") renderVeneraStore();
  if (viewId === "uranView") renderUranView();
  if (viewId === "neptunView") renderNeptunView();
  if (viewId === "marsView") renderMarsView();
  if (viewId === "saturnView") renderSaturnView();
  if (viewId === "yupiterView") renderYupiterView();
  if (viewId === "merkuriyView") renderMerkuriyView();
  if (viewId === "libraryView") renderLibraryView();
  if (viewId === "profileView") renderProfileView();
}

function openAiStoryQuick() {
  openAppView("libraryView");
  setTimeout(() => document.getElementById("aiStoryTopicInput")?.focus(), 200);
}

function renderProfileView() {
  const age = (typeof selectedChildAge !== "undefined" && selectedChildAge) ? selectedChildAge : 8;
  const gender = (typeof selectedChildGender !== "undefined" && selectedChildGender) ? selectedChildGender : "male";
  const stage = document.getElementById("profileAvatarStage");
  if (stage) stage.innerHTML = buildAvatarSvg(gender, age, getEquippedItems());
  const nameEl = document.getElementById("profileUserName");
  if (nameEl) nameEl.textContent = gender === "female" ? `Zukko Malika (${age} yosh) 🌟` : `Polvon Alloma (${age} yosh) 🚀`;
  const metaEl = document.getElementById("profileMetaLine");
  if (metaEl) metaEl.textContent = `${age} yosh • ${gender === "female" ? "Qiz bola (Madina ovozi)" : "O‘g‘il bola (Sardor ovozi)"}`;

  const grid = document.getElementById("profileStatsGrid");
  if (grid) {
    const coins = getCoins();
    const lessonsDone = JSON.parse(localStorage.getItem(COSMOS_STORAGE.COMPLETED_LESSONS) || "[]").length;
    const booksDone = JSON.parse(localStorage.getItem(COSMOS_STORAGE.COMPLETED_BOOKS) || "[]").length;
    const wordsCount = getSavedWords().length;
    grid.innerHTML = `
      <div class="profile-stat-card"><b>🪙 ${coins}</b><span>Gold Coinlar</span></div>
      <div class="profile-stat-card"><b>📘 ${lessonsDone}</b><span>Ingliz darslari</span></div>
      <div class="profile-stat-card"><b>📚 ${booksDone}</b><span>O‘qilgan kitoblar</span></div>
      <div class="profile-stat-card"><b>⭐ ${wordsCount}</b><span>Saqlangan so‘zlar</span></div>
    `;
  }
}

function goHomeHub() {
  if (typeof stopAllSpeech === "function") stopAllSpeech();
  if (typeof stopMarsWorkout === "function") stopMarsWorkout();
  openAppView("hubView");
}

function openYerAiChat(initialPrompt = "") {
  openAppView("chatView");
  const container = document.getElementById("chatContainer");
  if (container && container.children.length === 0 && typeof renderWelcomeMessage === "function") {
    renderWelcomeMessage(false);
  }
  if (initialPrompt && typeof sendQuickMessage === "function") {
    setTimeout(() => sendQuickMessage(initialPrompt), 180);
  }
}

/* ==================== #15 UZLUKSIZ JONLI SUHBAT (HANDS-FREE) ==================== */
function toggleHandsFree() {
  handsFreeMode = !handsFreeMode;
  if (typeof playMagicSound === "function") playMagicSound(handsFreeMode ? "select" : "tap");
  const btn = document.getElementById("handsFreeBtn");
  if (btn) {
    btn.classList.toggle("on", handsFreeMode);
    btn.innerHTML = handsFreeMode ? "<span>🎙️</span> <span>Hands-Free: YOQILGAN</span>" : "<span>🎙️</span> <span>Uzluksiz suhbat</span>";
  }
  showCosmosToast(handsFreeMode ? "Hands-Free yoqildi: AI javobidan keyin mikrofon o'zi ochiladi!" : "Hands-Free o'chirildi");
}

function maybeTriggerHandsFreeNextTurn() {
  if (!handsFreeMode || currentViewId !== "chatView") return;
  if (typeof isRecording !== "undefined" && isRecording) return;
  setTimeout(() => {
    if (handsFreeMode && currentViewId === "chatView" && typeof isRecording !== "undefined" && !isRecording) {
      if (typeof toggleVoiceInput === "function") toggleVoiceInput();
    }
  }, 550);
}

/* ==================== VENERA KIYIM DO'KONI ==================== */
function renderVeneraStore() {
  const grid = document.getElementById("veneraStoreGrid");
  const preview = document.getElementById("veneraAvatarPreview");
  const age = (typeof selectedChildAge !== "undefined" && selectedChildAge) ? selectedChildAge : 8;
  const gender = (typeof selectedChildGender !== "undefined" && selectedChildGender) ? selectedChildGender : "male";
  const owned = getOwnedItems();
  const equipped = getEquippedItems();
  if (preview) preview.innerHTML = buildAvatarSvg(gender, age, equipped);
  if (!grid) return;

  grid.innerHTML = STORE_ITEMS.map(item => {
    const isOwned = owned.includes(item.id);
    const isEq = equipped[item.slot] === item.id;
    let btnHtml = `<button class="cosmos-btn" style="width:100%;font-size:12px;padding:7px;" onclick="buyStoreItem('${item.id}')">🪙 ${item.price} Sotib olish</button>`;
    if (isEq) {
      btnHtml = `<button class="cosmos-btn cosmos-btn-green" style="width:100%;font-size:12px;padding:7px;" onclick="unequipStoreSlot('${item.slot}')">✅ Kiyilgan (Yechish)</button>`;
    } else if (isOwned) {
      btnHtml = `<button class="cosmos-btn cosmos-btn-blue" style="width:100%;font-size:12px;padding:7px;" onclick="equipStoreItem('${item.id}')">👕 Kiyish</button>`;
    }
    return `
      <div class="store-card ${isEq ? "equipped" : ""}">
        <div class="store-icon">${item.icon}</div>
        <b>${item.name}</b>
        <p>${item.desc}</p>
        ${btnHtml}
      </div>`;
  }).join("");
}

function buyStoreItem(itemId) {
  const item = STORE_ITEMS.find(x => x.id === itemId);
  if (!item) return;
  const coins = getCoins();
  if (coins < item.price) {
    if (typeof playMagicSound === "function") playMagicSound("tap");
    showCosmosToast(`Tanga yetarli emas! Yana ${item.price - coins} 🪙 yig‘ing.`);
    return;
  }
  setCoins(coins - item.price);
  const owned = getOwnedItems();
  if (!owned.includes(itemId)) owned.push(itemId);
  localStorage.setItem(COSMOS_STORAGE.OWNED, JSON.stringify(owned));
  equipStoreItem(itemId);
  if (typeof playMagicSound === "function") playMagicSound("finish");
  showCosmosToast(`${item.icon} ${item.name} sotib olindi va kiyildi!`);
}

function equipStoreItem(itemId) {
  const item = STORE_ITEMS.find(x => x.id === itemId);
  if (!item) return;
  const eq = getEquippedItems();
  eq[item.slot] = item.id;
  localStorage.setItem(COSMOS_STORAGE.EQUIPPED, JSON.stringify(eq));
  if (typeof playMagicSound === "function") playMagicSound("select");
  renderVeneraStore();
  refreshAvatarAndProfile();
}

function unequipStoreSlot(slot) {
  const eq = getEquippedItems();
  delete eq[slot];
  localStorage.setItem(COSMOS_STORAGE.EQUIPPED, JSON.stringify(eq));
  if (typeof playMagicSound === "function") playMagicSound("tap");
  renderVeneraStore();
  refreshAvatarAndProfile();
}

/* ==================== URAN INGLIZ TILI & LUG'AT (2 XIL DARAJA + LUG'AT + QIDIRISH + SAQLANGAN) ==================== */
let uranTab = "lessons";
let uranLevel = "beginner";

const URAN_LESSONS = {
  beginner: [
    { id: "b0_1", title: "Alifbo va Ilk So‘zlar (0 dan)", en: "Apple, Ball, Cat, Dog, Sun, Book", uz: "Olma, Koptok, Mushuk, Kuchuk, Quyosh, Kitob — 0 dan boshlovchilar uchun." },
    { id: "b0_2", title: "Salomlashish (Greetings)", en: "Hello! Good morning! How are you? I am great!", uz: "Salom! Xayrli tong! Qalaysiz? Men a’loman!" },
    { id: "b0_3", title: "Sonlar va Ranglar", en: "One, Two, Three, Four, Five. Red, Blue, Yellow, Green", uz: "1 dan 5 gacha sonlar va asosiy ranglar." },
    { id: "b0_4", title: "Oila a’zolari (My Family)", en: "Mother, Father, Brother, Sister. I love my family!", uz: "Ona, Ota, Aka/Uka, Opa/Singil — Men oilamni yaxshi ko‘raman!" },
    { id: "b0_5", title: "Hayvonlar (Animals)", en: "Lion, Elephant, Rabbit, Bird. The bird can fly!", uz: "Sher, Fil, Quyon, Qush — Qush ucha oladi!" }
  ],
  elementary: [
    { id: "e1", title: "Kundalik fe’llar (Daily Verbs)", en: "Wake up, Study, Play, Read, Sleep", uz: "Uyg‘onmoq, O‘qimoq, O‘ynamoq, Kitob o‘qimoq, Uxlamoq." },
    { id: "e2", title: "Koinot so‘zlari (Space)", en: "Planet, Star, Moon, Rocket. Earth is our home planet!", uz: "Sayyora, Yulduz, Oy, Raketa — Yer bizning uy sayyoramiz!" },
    { id: "e3", title: "Savol berish (Questions)", en: "Where do you live? What time is it? What is your favorite book?", uz: "Qayerda yashaysiz? Soat necha bo‘ldi? Sevimli kitobingiz qaysi?" },
    { id: "e4", title: "Dialog amaliyoti (Dialogue)", en: "Can you help me, please? Yes, of course! Thank you very much!", uz: "Iltimos, menga yordam bera olasizmi? Ha, albatta! Katta rahmat!" },
    { id: "e5", title: "Kelajak orzulari (Future Dreams)", en: "I want to be an astronaut and explore the stars!", uz: "Men kosmonavt bo‘lib yulduzlarni o‘rganishni xohlayman!" }
  ]
};
URAN_LESSONS.zero = URAN_LESSONS.beginner;

function getSavedWords() {
  try { return JSON.parse(localStorage.getItem(COSMOS_STORAGE.SAVED_WORDS) || "[]"); } catch (e) { return []; }
}

function saveWordToBank(enWord, uzWord, note = "") {
  const list = getSavedWords();
  const key = (enWord || "").trim().toLowerCase();
  if (!key) return;
  if (!list.some(x => x.en.toLowerCase() === key)) {
    list.unshift({ en: enWord.trim(), uz: (uzWord || "").trim(), note });
    localStorage.setItem(COSMOS_STORAGE.SAVED_WORDS, JSON.stringify(list));
    showCosmosToast(`⭐ "${enWord}" lug‘atingizga saqlandi!`);
  } else {
    showCosmosToast(`"${enWord}" allaqachon saqlangan!`);
  }
  if (currentViewId === "uranView") renderUranBody();
}

function saveWordFromEl(el) {
  if (!el) return;
  saveWordToBank(el.dataset.en || "", el.dataset.uz || "");
}

function speakWordFromEl(el) {
  if (!el) return;
  speakEnglishWord(el.dataset.speak || "");
}

function attrEsc(val) {
  return String(val || "")
    .replace(/&/g, "&amp;")
    .replace(/"/g, "&quot;")
    .replace(/</g, "&lt;")
    .replace(/>/g, "&gt;");
}

function removeSavedWord(idx) {
  const list = getSavedWords();
  list.splice(idx, 1);
  localStorage.setItem(COSMOS_STORAGE.SAVED_WORDS, JSON.stringify(list));
  if (typeof playMagicSound === "function") playMagicSound("tap");
  renderUranBody();
}

async function speakEnglishWord(text) {
  if (typeof playMagicSound === "function") playMagicSound("tap");
  const isBoy = (typeof selectedChildGender !== "undefined" && selectedChildGender === "male");
  const bases = typeof getApiBaseCandidates === "function" ? getApiBaseCandidates() : [""];
  for (const base of bases) {
    try {
      const res = await fetch(`${base}/api/tts`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text: text,
          language: "en-US",
          voice: isBoy ? "sardor" : "madina",
          child_age: (typeof selectedChildAge !== "undefined" ? selectedChildAge : 8) || 8,
          child_gender: isBoy ? "male" : "female"
        })
      });
      if (res.ok) {
        const d = await res.json();
        if (d.audio_base64 && typeof playStudioAudio === "function") {
          playStudioAudio(d.audio_base64);
          return;
        }
      }
    } catch (e) {}
  }
  if ("speechSynthesis" in window) {
    window.speechSynthesis.cancel();
    const u = new SpeechSynthesisUtterance(text);
    u.lang = "en-US";
    u.rate = 0.92;
    window.speechSynthesis.speak(u);
  }
}

function completeUranLesson(lessonId) {
  const done = JSON.parse(localStorage.getItem(COSMOS_STORAGE.COMPLETED_LESSONS) || "[]");
  if (!done.includes(lessonId)) {
    done.push(lessonId);
    localStorage.setItem(COSMOS_STORAGE.COMPLETED_LESSONS, JSON.stringify(done));
    addCoins(15, "Ingliz tili darsi yakunlandi!");
  } else {
    showCosmosToast("Bu darsni allaqachon a’lo bajargansiz! 🌟");
  }
  renderUranBody();
}

function renderUranView() {
  document.querySelectorAll("#uranTabs .tab-pill").forEach(b => b.classList.toggle("active", b.dataset.tab === uranTab));
  renderUranBody();
}

function setUranTab(tab) {
  uranTab = tab;
  if (typeof playMagicSound === "function") playMagicSound("tap");
  renderUranView();
}

function setUranLevel(lvl) {
  uranLevel = lvl;
  if (typeof playMagicSound === "function") playMagicSound("select");
  renderUranBody();
}

function renderUranBody() {
  const body = document.getElementById("uranBody");
  if (!body) return;

  if (uranTab === "lessons") {
    const done = JSON.parse(localStorage.getItem(COSMOS_STORAGE.COMPLETED_LESSONS) || "[]");
    const items = URAN_LESSONS[uranLevel] || URAN_LESSONS.beginner;
    body.innerHTML = `
      <div class="tab-row">
        <button class="tab-pill ${uranLevel === "beginner" || uranLevel === "zero" ? "active" : ""}" onclick="setUranLevel('beginner')">🌱 Beginner (0 dan)</button>
        <button class="tab-pill ${uranLevel === "elementary" ? "active" : ""}" onclick="setUranLevel('elementary')">🚀 Elementary</button>
      </div>
      ${items.map(l => {
        const isDone = done.includes(l.id);
        return `
          <div class="lesson-card">
            <div class="lesson-head">
              <b>${l.title}</b>
              <span style="font-size:11px;font-weight:800;color:${isDone ? "#16a34a" : "#d97706"}">${isDone ? "✅ Bajarildi" : "+15 🪙"}</span>
            </div>
            <div class="lesson-en">"${l.en}"</div>
            <div class="lesson-uz">${l.uz}</div>
            <div class="lesson-actions">
              <button class="chip-sm" data-speak="${attrEsc(l.en)}" onclick="speakWordFromEl(this)">🔊 Inglizcha eshitish</button>
              <button class="chip-sm" data-en="${attrEsc(l.en.split(',')[0])}" data-uz="${attrEsc(l.title)}" onclick="saveWordFromEl(this)">⭐ Saqlash</button>
              <button class="chip-sm gold" onclick="completeUranLesson('${l.id}')">${isDone ? "🌟 Qayta mashq" : "✅ O‘rgandim (+15 🪙)"}</button>
            </div>
          </div>`;
      }).join("")}
    `;
    return;
  }

  if (uranTab === "dict") {
    const vocabList = typeof extendedVocab !== "undefined" ? extendedVocab : [];
    const q = (document.getElementById("uranDictSearch")?.value || "").trim().toLowerCase();
    const filtered = q
      ? vocabList.filter(v => v.en.toLowerCase().includes(q) || v.uz.toLowerCase().includes(q))
      : vocabList.slice(0, 18);

    body.innerHTML = `
      <div class="sub-panel" style="display:flex;flex-direction:column;gap:8px;">
        <div style="display:flex;gap:6px;">
          <input id="uranDictSearch" class="cosmos-input" placeholder="So‘z qidiring (olma, apple, koinot...)" value="${typeof escapeHtml === "function" ? escapeHtml(q) : q}" oninput="filterUranLocalDict()" />
          <button class="cosmos-btn cosmos-btn-blue" onclick="searchOnlineDict()">🔍 Topish</button>
        </div>
        <div id="uranOnlineResult"></div>
      </div>
      <div id="uranDictList" style="display:flex;flex-direction:column;gap:8px;">
        ${renderDictCards(filtered)}
      </div>
    `;
    return;
  }

  if (uranTab === "translate") {
    body.innerHTML = `
      <div class="sub-panel" style="display:flex;flex-direction:column;gap:10px;">
        <b style="font-size:14px;">🌐 Tarjimon &amp; Talaffuz</b>
        <select id="uranTrLang" class="tr-select" style="margin:0;">
          <option value="auto">🔄 Avto (O‘zbek ↔ Ingliz)</option>
          <option value="en">🇬🇧 Ingliz tiliga</option>
          <option value="uz">🇺🇿 O‘zbek tiliga</option>
          <option value="ru">🇷🇺 Rus tiliga</option>
          <option value="ko">🇰🇷 Koreys tiliga</option>
          <option value="tr">🇹🇷 Turk tiliga</option>
          <option value="ar">🇸🇦 Arab tiliga</option>
          <option value="de">🇩🇪 Nemis tiliga</option>
        </select>
        <textarea id="uranTrInput" class="tr-textarea" placeholder="So‘z yoki gap yozing (masalan: what, kitob, hello)..."></textarea>
        <div style="display:flex;gap:8px;flex-wrap:wrap;">
          <button class="cosmos-btn cosmos-btn-blue" style="flex:1;" onclick="runInlineUranTranslate()">🌐 Tarjima qilish va eshitish</button>
          <button class="chip-sm" onclick="if(typeof openTranslatorModal==='function') openTranslatorModal()">🖼️ Kartochka</button>
        </div>
        <div id="uranTrOut"></div>
      </div>
    `;
    return;
  }

  // Saqlangan so'zlar
  const saved = getSavedWords();
  body.innerHTML = saved.length === 0
    ? `<div class="sub-panel" style="text-align:center;">
        <p style="font-size:14px;font-weight:700;">Hozircha saqlangan so‘zlar yo‘q ⭐</p>
        <p class="sub-muted" style="font-size:12.5px;margin-top:4px;">Darslar, Lug‘at yoki Tarjimon orqali yoqqan so‘zlaringizni saqlang!</p>
       </div>`
    : saved.map((w, i) => `
      <div class="lesson-card">
        <div class="lesson-head">
          <div class="lesson-en">${typeof escapeHtml === "function" ? escapeHtml(w.en) : w.en}</div>
          <button class="chip-sm" style="border-color:#fca5a5;background:#fef2f2;color:#b91c1c;" onclick="removeSavedWord(${i})">🗑️</button>
        </div>
        <div class="lesson-uz">${typeof escapeHtml === "function" ? escapeHtml(w.uz) : w.uz}</div>
        <div class="lesson-actions">
          <button class="chip-sm" data-speak="${attrEsc(w.en)}" onclick="speakWordFromEl(this)">🔊 Talaffuzni eshitish</button>
        </div>
      </div>`).join("");
}

function renderDictCards(list) {
  if (!list.length) {
    return `<div class="sub-panel"><p style="font-size:13px;">Lokal lug‘atda topilmadi — <b>"🔍 Topish"</b> tugmasini bosing, avtomatik tarjimon orqali topib talaffuzini ham aytib beraman!</p></div>`;
  }
  return list.map(v => `
    <div class="lesson-card">
      <div class="lesson-head">
        <span class="lesson-en">${v.icon || "📘"} ${attrEsc(v.en)}</span>
        <span style="font-size:12px;color:#64748b;">[${attrEsc(v.tr)}]</span>
      </div>
      <div class="lesson-uz">O‘zbekchasi: <b>${attrEsc(v.uz)}</b></div>
      <div class="lesson-actions">
        <button class="chip-sm" data-speak="${attrEsc(v.en)}" onclick="speakWordFromEl(this)">🔊 Eshitish</button>
        <button class="chip-sm gold" data-en="${attrEsc(v.en)}" data-uz="${attrEsc(v.uz)}" onclick="saveWordFromEl(this)">⭐ Saqlash</button>
      </div>
    </div>`).join("");
}

function filterUranLocalDict() {
  const q = (document.getElementById("uranDictSearch")?.value || "").trim().toLowerCase();
  const vocabList = typeof extendedVocab !== "undefined" ? extendedVocab : [];
  const filtered = q
    ? vocabList.filter(v => v.en.toLowerCase().includes(q) || v.uz.toLowerCase().includes(q))
    : vocabList.slice(0, 18);
  const box = document.getElementById("uranDictList");
  if (box) box.innerHTML = renderDictCards(filtered);
}

async function _translateAndRenderCard(text, targetLang, outBox) {
  if (!text || !outBox) return;
  outBox.innerHTML = `<span style="font-size:12.5px;color:#2563eb;">🔍 Tarjima qilinmoqda...</span>`;
  const bases = typeof getApiBaseCandidates === "function" ? getApiBaseCandidates() : [""];
  for (const base of bases) {
    try {
      const r = await fetch(`${base}/api/translate`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({
          text,
          target_lang: targetLang || "auto",
          child_age: (typeof selectedChildAge !== "undefined" ? selectedChildAge : 8) || 8,
          child_gender: (typeof selectedChildGender !== "undefined" ? selectedChildGender : "male") || "male"
        })
      });
      if (r.ok) {
        const d = await r.json();
        if (d.translated) {
          if (typeof lastTranslateSummary !== "undefined") {
            lastTranslateSummary = {
              orig: text,
              translated: d.translated,
              langName: d.target_name || d.target_lang || targetLang,
              audio: d.audio_base64 || null
            };
          }
          const safeQ = typeof escapeHtml === "function" ? escapeHtml(text) : text;
          const safeTr = typeof escapeHtml === "function" ? escapeHtml(d.translated) : d.translated;
          const speakTarget = d.target_lang && d.target_lang !== "uz" ? d.translated : text;
          outBox.innerHTML = `
            <div class="lesson-card" style="background:#eff6ff;margin-top:4px;">
              <div class="lesson-en">${safeQ} → ${safeTr}</div>
              ${d.romanization ? `<div class="lesson-uz">Talaffuz: [${typeof escapeHtml === "function" ? escapeHtml(d.romanization) : d.romanization}]</div>` : ""}
              <div class="lesson-actions">
                <button class="chip-sm" data-speak="${attrEsc(speakTarget)}" data-lang="${attrEsc(d.target_lang || 'en')}" onclick="speakCustomText(this.dataset.speak, null, this.dataset.lang)">🔊 Eshitish</button>
                <button class="chip-sm gold" data-en="${attrEsc(text)}" data-uz="${attrEsc(d.translated)}" onclick="saveWordFromEl(this)">⭐ Saqlash</button>
              </div>
            </div>`;
          if (d.audio_base64 && typeof playStudioAudio === "function") playStudioAudio(d.audio_base64);
          return;
        }
      }
    } catch (e) {}
  }
  outBox.innerHTML = `<span style="font-size:12px;color:#b91c1c;">Serverga ulanib bo‘lmadi, qaytadan urinib ko‘ring.</span>`;
}

async function searchOnlineDict() {
  const q = (document.getElementById("uranDictSearch")?.value || "").trim();
  const resBox = document.getElementById("uranOnlineResult");
  await _translateAndRenderCard(q, "auto", resBox);
}

async function runInlineUranTranslate() {
  const txt = (document.getElementById("uranTrInput")?.value || "").trim();
  const tl = document.getElementById("uranTrLang")?.value || "auto";
  const outBox = document.getElementById("uranTrOut");
  await _translateAndRenderCard(txt, tl, outBox);
}

/* ==================== NEPTUN HIS-TUYG'U DARAXTI + EMOJI ALMASHTIRISH + AI MEHR ==================== */
const DEFAULT_MOODS = [
  { emoji: "😊", label: "Xursand", leaf: "#22c55e", reply: "Voy, juda zo‘r! Tabassuming daraxtni ham gullatib yubordi! Bugun seni nima bunchalik xursand qildi?" },
  { emoji: "😢", label: "Xafa", leaf: "#38bdf8", reply: "Nega xafa bo‘lding, aziz do‘stim? Nima bo‘ldi? Menga bemalol yozib ber — men seni tinglayman va ko‘nglingni ko‘taraman! 💙" },
  { emoji: "😡", label: "Jahlim chiqdi", leaf: "#f97316", reply: "Chu-qur nafas olamiz... Nima seni ranjitdi yoki jahlingni chiqardi? Menga aytib bersang, yengil tortasan!" },
  { emoji: "🤩", label: "Hayajonli", leaf: "#eab308", reply: "Ajoyib energiya! Nima yangiliklar bor, kichik allomam?" },
  { emoji: "😴", label: "Charchadim", leaf: "#818cf8", reply: "Dam olish ham juda muhim! Biroz suv ichib, nafas mashqi qilamizmi?" },
  { emoji: "😰", label: "Qo‘rqyapman", leaf: "#14b8a6", reply: "Qo‘rqma, do‘stim, men yoningdaman! Nima seni tashvishga solyapti? Birga yechim topamiz." }
];
const EXTRA_STICKER_BANK = ["🥳", "😎", "🤗", "🥺", "😌", "😭", "🤯", "😇", "🥹", "🫶", "🌈", "🍀"];
let selectedMoodIdx = 0;

function getMoodButtons() {
  try {
    const raw = JSON.parse(localStorage.getItem(COSMOS_STORAGE.MOOD_EMOJIS) || "null");
    if (Array.isArray(raw) && raw.length) return raw;
  } catch (e) {}
  return DEFAULT_MOODS;
}

function swapMoodEmojis() {
  const moods = getMoodButtons();
  const offset = Math.floor(Math.random() * EXTRA_STICKER_BANK.length);
  const updated = moods.map((m, i) => ({
    ...m,
    emoji: EXTRA_STICKER_BANK[(offset + i * 2) % EXTRA_STICKER_BANK.length]
  }));
  localStorage.setItem(COSMOS_STORAGE.MOOD_EMOJIS, JSON.stringify(updated));
  if (typeof playMagicSound === "function") playMagicSound("select");
  renderNeptunView();
}

function resetMoodEmojis() {
  localStorage.removeItem(COSMOS_STORAGE.MOOD_EMOJIS);
  if (typeof playMagicSound === "function") playMagicSound("tap");
  renderNeptunView();
}

function renderMoodTreeSvg(leafColor, emoji) {
  return `
    <svg viewBox="0 0 180 170" xmlns="http://www.w3.org/2000/svg">
      <ellipse cx="90" cy="156" rx="56" ry="9" fill="rgba(14,116,144,0.18)"/>
      <path d="M78 152 Q82 115 80 86 L100 86 Q98 115 102 152 Z" fill="#92400e"/>
      <path d="M84 105 L62 84 L68 78 L88 96 Z" fill="#92400e"/>
      <path d="M96 105 L118 84 L112 78 L92 96 Z" fill="#92400e"/>
      <circle cx="90" cy="54" r="38" fill="${leafColor}" opacity="0.92"/>
      <circle cx="58" cy="70" r="26" fill="${leafColor}" opacity="0.88"/>
      <circle cx="122" cy="70" r="26" fill="${leafColor}" opacity="0.88"/>
      <circle cx="72" cy="40" r="22" fill="#ffffff" opacity="0.16"/>
      <text x="64" y="64" font-size="20">${emoji}</text>
      <text x="106" y="72" font-size="18">${emoji}</text>
      <text x="86" y="38" font-size="18">✨</text>
    </svg>`;
}

function pickMood(idx) {
  selectedMoodIdx = idx;
  if (typeof playMagicSound === "function") playMagicSound("select");
  const moods = getMoodButtons();
  const m = moods[idx] || moods[0];
  const treeBox = document.getElementById("neptunTreeStage");
  if (treeBox) treeBox.innerHTML = renderMoodTreeSvg(m.leaf, m.emoji);
  document.querySelectorAll(".mood-emoji-btn").forEach((b, i) => b.classList.toggle("active", i === idx));
  const replyEl = document.getElementById("neptunAiCareBox");
  if (replyEl) {
    replyEl.innerHTML = `<b>🌳 Kayfiyat Daraxti (${m.emoji} ${m.label}):</b><br>${m.reply}`;
    if (typeof speakCustomText === "function") speakCustomText(m.reply);
  }
}

async function sendMoodNoteToTree() {
  const inp = document.getElementById("neptunMoodInput");
  const txt = (inp?.value || "").trim();
  const moods = getMoodButtons();
  const m = moods[selectedMoodIdx] || moods[0];
  const careBox = document.getElementById("neptunAiCareBox");
  if (!txt) {
    pickMood(selectedMoodIdx);
    return;
  }
  if (typeof playMagicSound === "function") playMagicSound("send");
  inp.value = "";
  if (careBox) careBox.innerHTML = `<i>🌳 Daraxt va AI tinglamoqda...</i>`;

  const logs = JSON.parse(localStorage.getItem(COSMOS_STORAGE.MOOD_LOG) || "[]");
  logs.unshift({ emoji: m.emoji, label: m.label, text: txt, time: new Date().toLocaleTimeString() });
  localStorage.setItem(COSMOS_STORAGE.MOOD_LOG, JSON.stringify(logs.slice(0, 12)));

  const prompt = `Bola Neptun Kayfiyat Daraxtida o'z his-tuyg'usini bildirdi. Tanlagan emojisi: ${m.emoji} (${m.label}). Bolaning yozgan gapi: "${txt}". Agar xafa yoki ranjigan bo'lsa, albatta "Nega xafa bo'lding, nima bo'ldi?" deb mehr bilan so'rab, ko'nglini ko'tarib javob ber.`;
  if (typeof fetchAntigravityChat === "function") {
    const res = await fetchAntigravityChat(prompt);
    if (res && res.reply) {
      if (careBox) careBox.innerHTML = `<b>🌳 Alloma & Kayfiyat Daraxti:</b><br>${typeof escapeHtml === "function" ? escapeHtml(res.reply) : res.reply}`;
      if (res.audioDataUrl && typeof playStudioAudio === "function") playStudioAudio(res.audioDataUrl);
      else if (typeof speakCustomText === "function") speakCustomText(res.reply);
      addCoins(10, "His-tuyg‘ularingizni bo‘lishdingiz!");
      renderMoodHistoryList();
      return;
    }
  }
  if (careBox) careBox.innerHTML = `<b>🌳 Daraxt javobi:</b><br>${m.reply}`;
  addCoins(10, "Kayfiyat daraxtiga yozdingiz!");
  renderMoodHistoryList();
}

function renderMoodHistoryList() {
  const box = document.getElementById("neptunHistoryList");
  if (!box) return;
  const logs = JSON.parse(localStorage.getItem(COSMOS_STORAGE.MOOD_LOG) || "[]");
  box.innerHTML = logs.slice(0, 4).map(l => `
    <div style="font-size:12px;padding:6px 10px;border-radius:10px;background:rgba(6,182,212,0.08);margin-top:6px;">
      ${l.emoji} <b>${l.label}</b>: "${typeof escapeHtml === "function" ? escapeHtml(l.text) : l.text}" <span style="opacity:0.6;">(${l.time})</span>
    </div>`).join("");
}

function renderNeptunView() {
  const moods = getMoodButtons();
  const cur = moods[selectedMoodIdx] || moods[0];
  const emojisBox = document.getElementById("neptunEmojisGrid");
  const treeBox = document.getElementById("neptunTreeStage");
  if (treeBox) treeBox.innerHTML = renderMoodTreeSvg(cur.leaf, cur.emoji);
  if (emojisBox) {
    emojisBox.innerHTML = moods.map((m, i) => `
      <button class="mood-emoji-btn ${i === selectedMoodIdx ? "active" : ""}" onclick="pickMood(${i})">
        <span style="font-size:18px;">${m.emoji}</span> <span>${m.label}</span>
      </button>`).join("");
  }
  renderMoodHistoryList();
}

/* ==================== MARS JONLI SPORT MURABBIYI ODAMCHA ==================== */
const MARS_MOVES = [
  { cls: "coach-anim-arms-up", title: "1-mashq: Qo‘llarni tepaga ko‘tarish", say: "Men bunday qilaman — sen ham men bilan birga qil! Qo‘llaringni tepaga cho‘zib chuqur nafas olamiz!" },
  { cls: "coach-anim-jump", title: "2-mashq: Quvnoq sakrash", say: "Endi men bunday qilaman — birga sakraymiz! Bir, ikki, uch, juda zo‘r!" },
  { cls: "coach-anim-run", title: "3-mashq: Joyida yugurish", say: "Yana birga qilamiz! Xuddi men kabi joyingda tez-tez yugur!" },
  { cls: "coach-anim-stretch", title: "4-mashq: Bo‘yin va ko‘zlarga dam", say: "Barakalla! Endi boshimizni sekin o‘ngga va chapga egib dam oldiramiz!" }
];
let marsTimer = null;
let marsRunning = false;

function renderMarsView() {
  stopMarsWorkout(false);
}

function startMarsWorkout() {
  if (marsRunning) return;
  if (typeof playMagicSound === "function") playMagicSound("next");
  marsRunning = true;
  let step = 0;

  const runStep = () => {
    if (!marsRunning || step >= MARS_MOVES.length) {
      stopMarsWorkout(false);
      const st = document.getElementById("marsCoachTitle");
      if (st) st.textContent = "🏆 Ajoyib! Barcha mashqlarni birga bajardik!";
      addCoins(20, "Mars sport mashqi bajarildi!");
      return;
    }
    const mv = MARS_MOVES[step];
    const svg = document.getElementById("marsCoachSvg");
    const ttl = document.getElementById("marsCoachTitle");
    const sub = document.getElementById("marsCoachSub");
    if (svg) svg.setAttribute("class", `mars-coach-svg ${mv.cls}`);
    if (ttl) ttl.textContent = mv.title;
    if (sub) sub.textContent = mv.say;
    if (typeof speakCustomText === "function") speakCustomText(mv.say);

    let sec = 8;
    const cnt = document.getElementById("marsCountdown");
    if (cnt) cnt.textContent = `${sec} soniya`;
    clearInterval(marsTimer);
    marsTimer = setInterval(() => {
      sec -= 1;
      if (cnt) cnt.textContent = `${Math.max(0, sec)} soniya`;
      if (sec <= 0) {
        clearInterval(marsTimer);
        step += 1;
        runStep();
      }
    }, 1000);
  };
  runStep();
}

function stopMarsWorkout(withChime = true) {
  marsRunning = false;
  clearInterval(marsTimer);
  if (withChime && typeof playMagicSound === "function") playMagicSound("tap");
  const svg = document.getElementById("marsCoachSvg");
  if (svg) svg.setAttribute("class", "mars-coach-svg");
  const cnt = document.getElementById("marsCountdown");
  if (cnt) cnt.textContent = "Tayyor! Boshlashni bosing 🏃";
}

/* ==================== KUTUBXONA — O'ZBEKCHA, INGLIZCHA, RUSCHA KITOBLAR (O'QISH & O'Z TILIDA ESHITISH) ==================== */
let libraryLangFilter = "all";
const LIBRARY_BOOKS = [
  {
    id: "book_ulugbek",
    lang: "uz",
    tag: "🇺🇿 O‘zbekcha • Alloma",
    title: "Mirzo Ulug‘bek va Yulduzlar",
    summary: "Samarqandda rasadxona qurib, 1018 ta yulduzni sanagan olim bobomiz haqida.",
    text: "Bundan qariyb olti yuz yil avval Samarqandda Mirzo Ulug‘bek ismli buyuk olim yashagan. U bolaligidan osmonga qarab: Yulduzlar nega miltillaydi, sayyoralar qayerga uchadi, deb o‘ylardi. Katta bo‘lgach, u ulkan rasadxona qurdi va o‘sha davrning eng aniq yulduzlar xaritasini yaratdi."
  },
  {
    id: "book_xorazmiy",
    lang: "uz",
    tag: "🇺🇿 O‘zbekcha • Matematika",
    title: "Al-Xorazmiy va Algoritm Siri",
    summary: "Kompyuter va telefonlar ishlatadigan 'Algoritm' so‘zi qanday paydo bo‘lgan?",
    text: "Siz hozir ishlatayotgan telefon va kompyuterlarning barchasi Algoritm qoidalari asosida ishlaydi. Bu so‘z bizning buyuk ajdodimiz Muhammad ibn Muso al-Xorazmiy nomidan kelib chiqqan! Al-Xorazmiy nol raqamini hamda Algebra fanini dunyoga tanitgan."
  },
  {
    id: "book_fox",
    lang: "uz",
    tag: "🇺🇿 O‘zbekcha • Ertak",
    title: "Zukko Tulkicha va Sehrli Kitob",
    summary: "O‘rmonda tilladan yasalgan kitobni topgan kichik tulkicha hikoyasi.",
    text: "Bir kuni kichik Zukko tulkicha o‘rmon chetida yaltirab turgan sehrli kitobni topib oldi. Kitobni ochsa, har bir sahifada savol yozilgan ekan. Tulkicha har safar to‘g‘ri javob topsa, o‘rmondagi barcha daraxtlar kumush chiroqdek porlab ketar ekan!"
  },
  {
    id: "book_en_astronaut",
    lang: "en",
    tag: "🇬🇧 English • Space Story",
    title: "The Little Astronaut and the Moon",
    summary: "Kichik kosmonavt Leo va Oy sirlari haqida sodda inglizcha hikoya.",
    text: "One night, little Leo built a silver rocket in his room. Whoosh! He flew past shining stars and landed softly on the smiling Moon. The Moon said: Keep reading books, Leo, because knowledge is the fastest rocket in the universe!"
  },
  {
    id: "book_en_lion",
    lang: "en",
    tag: "🇬🇧 English • Animal Tale",
    title: "Leo the Curious Lion",
    summary: "Har kuni yangi inglizcha so‘zlar o‘rganishni yaxshi ko‘radigan quvnoq shervacha.",
    text: "In a sunny green forest lived a young lion named Leo. Every morning he asked his friends new questions: Why is the sky blue? How do birds sing? By sharing kindness and learning together, Leo became the wisest and happiest friend in the forest."
  },
  {
    id: "book_en_apple",
    lang: "en",
    tag: "🇬🇧 English • Wisdom",
    title: "The Magic Apple Tree",
    summary: "Mehnatkashlik va do‘stlik haqidagi oson inglizcha ertak.",
    text: "A kind little girl watered a tiny apple tree every morning. Soon the tree grew tall and gave golden apples to all the children in the village. She learned that patience and daily care make every dream bloom."
  },
  {
    id: "book_ru_cosmos",
    lang: "ru",
    tag: "🇷🇺 Русский • Космос",
    title: "Маленький Космонавт и Звёзды",
    summary: "Yulduzlarga sayohat qilgan jasur bola haqidagi ruscha hikoya.",
    text: "Жил-был любознательный мальчик по имени Тимур. Каждую ночь он смотрел на звёздное небо и мечтал увидеть восемь планет. Однажды добрая звезда подарила ему волшебный телескоп знаний — и с тех пор каждое новое слово приближало его к мечте!"
  },
  {
    id: "book_ru_fox",
    lang: "ru",
    tag: "🇷🇺 Русский • Сказка",
    title: "Умный Лисёнок и Лесная Школа",
    summary: "O‘rmon maktabida do‘stlariga yordam bergan aqlli tulkicha haqida.",
    text: "В солнечном лесу открылась школа для зверят. Рыжий лисёнок очень любил читать сказки и решать задачки на планете Сатурн. Когда бельчонок забыл правило счёта, лисёнок с улыбкой помог другу — ведь знания становятся больше, когда ими делишься!"
  },
  {
    id: "book_ru_robot",
    lang: "ru",
    tag: "🇷🇺 Русский • Фантастика",
    title: "Сказка о Добром Роботе",
    summary: "Bolalarga tillar va intizomni o‘rgatuvchi mehribon robot hikoyasi.",
    text: "Маленький робот Бип умел говорить на узбекском, английском и русском языках. Каждое утро он делал зарядку на Марсе и читал книги друзьям. Робот знал главный секрет: доброе слово и двадцать минут учёбы каждый день творят настоящие чудеса!"
  }
];
let currentBookObj = null;

function setLibraryLang(langCode) {
  libraryLangFilter = langCode || "all";
  if (typeof playMagicSound === "function") playMagicSound("tap");
  renderLibraryView();
}

function renderLibraryView() {
  document.querySelectorAll("#libraryLangTabs .tab-pill").forEach(b => b.classList.toggle("active", b.dataset.lang === libraryLangFilter));
  const listEl = document.getElementById("libraryBookList");
  const readerEl = document.getElementById("libraryReaderBox");
  if (readerEl) readerEl.style.display = currentBookObj ? "block" : "none";
  if (!listEl) return;
  const done = JSON.parse(localStorage.getItem(COSMOS_STORAGE.COMPLETED_BOOKS) || "[]");
  const visible = libraryLangFilter === "all" ? LIBRARY_BOOKS : LIBRARY_BOOKS.filter(b => b.lang === libraryLangFilter);
  listEl.innerHTML = visible.map(b => {
    const isRead = done.includes(b.id);
    return `
      <div class="book-card">
        <div style="display:flex;justify-content:space-between;align-items:center;">
          <span class="book-badge">${b.tag}</span>
          <span style="font-size:11px;font-weight:800;color:${isRead ? "#16a34a" : "#d97706"}">${isRead ? "✅ O‘qilgan" : "+25 🪙"}</span>
        </div>
        <b style="font-size:14.5px;">${b.title}</b>
        <p style="font-size:12.5px;color:#64748b;">${b.summary}</p>
        <div class="lesson-actions">
          <button class="cosmos-btn" style="padding:7px 12px;font-size:12px;" onclick="openBookReader('${b.id}')">📖 O‘qish</button>
          <button class="cosmos-btn cosmos-btn-blue" style="padding:7px 12px;font-size:12px;" onclick="listenBookNow('${b.id}')">🔊 Eshitish</button>
        </div>
      </div>`;
  }).join("");
}

function openBookReader(bookId) {
  const b = LIBRARY_BOOKS.find(x => x.id === bookId);
  if (!b) return;
  currentBookObj = b;
  if (typeof playMagicSound === "function") playMagicSound("open");
  const reader = document.getElementById("libraryReaderBox");
  if (reader) {
    reader.style.display = "block";
    document.getElementById("readerTitle").textContent = b.title;
    document.getElementById("readerBody").textContent = b.text;
    reader.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
}

function listenBookNow(bookId) {
  const b = bookId ? LIBRARY_BOOKS.find(x => x.id === bookId) : currentBookObj;
  if (!b) return;
  openBookReader(b.id);
  const bookLang = b.lang || "auto";
  if (typeof speakCustomText === "function") speakCustomText(`${b.title}. ${b.text}`, null, bookLang);
}

function markCurrentBookDone() {
  if (!currentBookObj) return;
  const done = JSON.parse(localStorage.getItem(COSMOS_STORAGE.COMPLETED_BOOKS) || "[]");
  if (!done.includes(currentBookObj.id)) {
    done.push(currentBookObj.id);
    localStorage.setItem(COSMOS_STORAGE.COMPLETED_BOOKS, JSON.stringify(done));
    addCoins(25, `"${currentBookObj.title}" kitobi o‘qildi!`);
  } else {
    showCosmosToast("Siz bu kitobni allaqachon o‘qib bo‘lgansiz! 📚");
  }
  renderLibraryView();
}

async function generateAiStoryInLibrary() {
  const topic = (document.getElementById("aiStoryTopicInput")?.value || "").trim() || "Kichik kosmonavt va aqlli robot";
  const storyLang = document.getElementById("aiStoryLangSelect")?.value || "uz";
  if (typeof playMagicSound === "function") playMagicSound("send");
  const reader = document.getElementById("libraryReaderBox");
  if (reader) {
    reader.style.display = "block";
    document.getElementById("readerTitle").textContent = `✨ Hikoya: ${topic}`;
    document.getElementById("readerBody").textContent = "Alloma AI hikoya yozmoqda... ⏳";
  }
  const prompt = storyLang === "en"
    ? `Write a short, inspiring, magical children's story in simple clear English about "${topic}" for kids aged 7-11. Write ONLY in English.`
    : (storyLang === "ru"
      ? `Напиши короткую добрую и увлекательную детскую сказку на русском языке на тему "${topic}" для детей 7–11 лет. Пиши только на русском языке.`
      : `Menga "${topic}" mavzusida bolalar uchun qiziqarli, ibratli va sehrli kichik hikoya yozib ber!`);
  if (typeof fetchAntigravityChat === "function") {
    const res = await fetchAntigravityChat(prompt);
    if (res && res.reply) {
      currentBookObj = { id: "ai_custom_" + Date.now(), lang: storyLang, title: topic, text: res.reply };
      document.getElementById("readerBody").textContent = res.reply;
      if (res.audioDataUrl && typeof playStudioAudio === "function") playStudioAudio(res.audioDataUrl);
      else if (typeof speakCustomText === "function") speakCustomText(res.reply, null, storyLang);
      addCoins(15, "Yangi AI hikoya eshitildi!");
    }
  }
}

/* ==================== SATURN MATEMATIKA, YUPITER TAYMER, MERKURIY ERTAK ==================== */
let saturnAnswer = 0;
function renderSaturnView() {
  const box = document.getElementById("saturnQuizBox");
  if (!box) return;
  const age = (typeof selectedChildAge !== "undefined" && selectedChildAge) ? selectedChildAge : 8;
  const maxN = age <= 8 ? 15 : 40;
  const a = 3 + Math.floor(Math.random() * maxN);
  const b = 2 + Math.floor(Math.random() * (age <= 8 ? 10 : 20));
  const useMul = age >= 9 && Math.random() > 0.5;
  saturnAnswer = useMul ? (a % 12 + 2) * (b % 9 + 2) : a + b;
  const expr = useMul ? `${a % 12 + 2} × ${b % 9 + 2} = ?` : `${a} + ${b} = ?`;
  box.innerHTML = `
    <div style="font-size:24px;font-weight:900;color:#d97706;margin:8px 0;">🪐 ${expr}</div>
    <div style="display:flex;gap:8px;">
      <input id="saturnAnsInput" type="number" class="cosmos-input" placeholder="Javobni yozing...">
      <button class="cosmos-btn" onclick="checkSaturnAnswer()">Tekshirish</button>
    </div>
    <div id="saturnFeedback" style="font-size:13px;font-weight:700;margin-top:8px;"></div>`;
}
function checkSaturnAnswer() {
  const val = parseInt(document.getElementById("saturnAnsInput")?.value || "", 10);
  const fb = document.getElementById("saturnFeedback");
  if (val === saturnAnswer) {
    if (fb) fb.innerHTML = `<span style="color:#16a34a;">🎉 Barakalla! To‘g‘ri javob: ${saturnAnswer}!</span>`;
    addCoins(10, "Saturn masalasi yechildi!");
    setTimeout(renderSaturnView, 1200);
  } else {
    if (typeof playMagicSound === "function") playMagicSound("tap");
    if (fb) fb.innerHTML = `<span style="color:#d97706;">Yana bir bor urinib ko‘ring, kichik alloma! 💡</span>`;
  }
}

let yupiterTimer = null;
let yupiterSec = 20 * 60;
function renderYupiterView() {
  const disp = document.getElementById("yupiterTimerDisp");
  if (disp) {
    const m = String(Math.floor(yupiterSec / 60)).padStart(2, "0");
    const s = String(yupiterSec % 60).padStart(2, "0");
    disp.textContent = `${m}:${s}`;
  }
}
function startYupiterTimer() {
  if (typeof playMagicSound === "function") playMagicSound("next");
  clearInterval(yupiterTimer);
  yupiterTimer = setInterval(() => {
    yupiterSec = Math.max(0, yupiterSec - 1);
    renderYupiterView();
    if (yupiterSec === 0) {
      clearInterval(yupiterTimer);
      addCoins(30, "20 daqiqalik reja bajarildi!");
      yupiterSec = 20 * 60;
    }
  }, 1000);
}
function pauseYupiterTimer() {
  clearInterval(yupiterTimer);
  if (typeof playMagicSound === "function") playMagicSound("tap");
}

function renderMerkuriyView() {}

/* ==================== #17 CHIROYLI TARJIMA KARTOCHKASI (PNG CANVAS) ==================== */
function openTranslateCardCanvas() {
  if (typeof lastTranslateSummary === "undefined" || !lastTranslateSummary) return;
  if (typeof playMagicSound === "function") playMagicSound("select");
  const canvas = document.createElement("canvas");
  canvas.width = 760;
  canvas.height = 420;
  const ctx = canvas.getContext("2d");

  const grad = ctx.createLinearGradient(0, 0, 760, 420);
  grad.addColorStop(0, "#1e3a8a");
  grad.addColorStop(0.55, "#2563eb");
  grad.addColorStop(1, "#f59e0b");
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, 760, 420);

  ctx.fillStyle = "rgba(255,255,255,0.95)";
  ctx.beginPath();
  if (typeof ctx.roundRect === "function") {
    ctx.roundRect(28, 28, 704, 364, 26);
  } else {
    ctx.rect(28, 28, 704, 364);
  }
  ctx.fill();

  ctx.fillStyle = "#1d4ed8";
  ctx.font = "bold 22px sans-serif";
  ctx.fillText(`🌐 Kichik Alloma Tarjimon • ${lastTranslateSummary.langName}`, 58, 76);

  ctx.fillStyle = "#64748b";
  ctx.font = "bold 20px sans-serif";
  ctx.fillText("Asl so‘z / matn:", 58, 134);
  ctx.fillStyle = "#0f172a";
  ctx.font = "bold 36px sans-serif";
  ctx.fillText(String(lastTranslateSummary.orig).slice(0, 32), 58, 180);

  ctx.fillStyle = "#d97706";
  ctx.font = "bold 20px sans-serif";
  ctx.fillText("Tarjimasi:", 58, 244);
  ctx.fillStyle = "#1e3a8a";
  ctx.font = "bold 40px sans-serif";
  ctx.fillText(String(lastTranslateSummary.translated).slice(0, 30), 58, 294);

  ctx.fillStyle = "#64748b";
  ctx.font = "18px sans-serif";
  ctx.fillText("🚀 Kichik Alloma AI — 8 Sayyora Bilim Olami", 58, 356);

  const dataUrl = canvas.toDataURL("image/png");
  const prev = document.getElementById("trCardPreviewWrap");
  if (prev) {
    prev.innerHTML = `
      <img src="${dataUrl}" alt="Tarjima kartochkasi" style="width:100%;border-radius:14px;border:1.5px solid #93c5fd;margin-top:8px;">
      <a href="${dataUrl}" download="kichikalloma-tarjima.png" class="tr-mini-btn" style="display:inline-block;margin-top:6px;text-decoration:none;">⬇️ Kartochkani yuklab olish</a>
    `;
  }
}

window.addEventListener("DOMContentLoaded", () => {
  applyTheme(localStorage.getItem(COSMOS_STORAGE.THEME) === "dark");
  setCoins(getCoins());
  refreshAvatarAndProfile();
});
