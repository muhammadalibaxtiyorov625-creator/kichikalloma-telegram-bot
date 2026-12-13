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

  const suitMain =
    eq.suit === "suit_gold" ? "#f59e0b" :
    eq.suit === "suit_hero" ? "#dc2626" :
    eq.suit === "suit_lab" ? "#f8fafc" :
    (isGirl ? "#ec4899" : "#2563eb");
  const suitAccent =
    eq.suit === "suit_gold" ? "#fef08a" :
    eq.suit === "suit_hero" ? "#fbbf24" :
    eq.suit === "suit_lab" ? "#38bdf8" :
    (isGirl ? "#fbcfe8" : "#93c5fd");
  const pantsColor = eq.suit === "suit_gold" ? "#b45309" : (eq.suit === "suit_lab" ? "#334155" : "#1e293b");

  const capeSvg = eq.suit === "suit_hero"
    ? `<path d="M32 56 L14 106 L96 106 L78 56 Z" fill="#b91c1c" opacity="0.92"/>`
    : "";
  const rocketSvg = eq.acc === "acc_rocket"
    ? `<g>
        <rect x="17" y="54" width="12" height="28" rx="5" fill="#94a3b8" stroke="#334155" stroke-width="1.5"/>
        <rect x="81" y="54" width="12" height="28" rx="5" fill="#94a3b8" stroke="#334155" stroke-width="1.5"/>
        <polygon points="18,82 28,82 23,95" fill="#f97316"/>
        <polygon points="82,82 92,82 87,95" fill="#f97316"/>
       </g>`
    : "";

  const hairBack = isGirl
    ? `<path d="M31 36 Q28 62 36 66 L74 66 Q82 62 79 36 Z" fill="#581c0c"/>`
    : "";
  const hairFront = isGirl
    ? `<path d="M34 33 Q38 14 55 14 Q72 14 76 33 Q67 24 55 24 Q43 24 34 33 Z" fill="#581c0c"/>
       <circle cx="33" cy="24" r="4.5" fill="#f472b6"/><circle cx="77" cy="24" r="4.5" fill="#f472b6"/>`
    : `<path d="M35 31 Q37 14 55 14 Q73 14 75 31 Q66 23 55 24 Q44 23 35 31 Z" fill="#1e293b"/>`;

  const hatSvg =
    eq.hat === "crown_star"
      ? `<polygon points="37,18 41,5 48,13 55,2 62,13 69,5 73,18" fill="#fbbf24" stroke="#b45309" stroke-width="1.8"/>
         <circle cx="55" cy="11" r="2.3" fill="#ef4444"/><circle cx="44" cy="14" r="1.8" fill="#3b82f6"/><circle cx="66" cy="14" r="1.8" fill="#3b82f6"/>`
      : eq.hat === "hat_wizard"
      ? `<polygon points="36,20 55,-1 74,20" fill="#4f46e5" stroke="#312e81" stroke-width="1.8"/>
         <rect x="29" y="17" width="52" height="6" rx="3" fill="#4338ca"/>
         <text x="55" y="14" text-anchor="middle" font-size="8" fill="#fde047">★</text>`
      : eq.hat === "helmet_sun"
      ? `<circle cx="55" cy="34" r="26" fill="rgba(56,189,248,0.16)" stroke="#38bdf8" stroke-width="2.6"/>
         <path d="M36 22 Q44 12 60 13" fill="none" stroke="#ffffff" stroke-width="2.5" stroke-linecap="round" opacity="0.8"/>
         <rect x="31" y="52" width="48" height="7" rx="3.5" fill="#94a3b8"/>`
      : "";

  const glassesSvg = eq.acc === "acc_glasses"
    ? `<rect x="40" y="30" width="13" height="9" rx="3" fill="#0f172a" stroke="#38bdf8" stroke-width="1.3"/>
       <rect x="57" y="30" width="13" height="9" rx="3" fill="#0f172a" stroke="#38bdf8" stroke-width="1.3"/>
       <line x1="53" y1="34" x2="57" y2="34" stroke="#38bdf8" stroke-width="1.8"/>`
    : `<circle cx="47" cy="34" r="2.6" fill="#0f172a"/><circle cx="63" cy="34" r="2.6" fill="#0f172a"/>
       <circle cx="48" cy="33" r="0.9" fill="#ffffff"/><circle cx="64" cy="33" r="0.9" fill="#ffffff"/>`;

  return `
    <svg viewBox="0 0 110 124" xmlns="http://www.w3.org/2000/svg">
      <ellipse cx="55" cy="117" rx="28" ry="5" fill="rgba(15,23,42,0.16)"/>
      ${capeSvg}
      ${rocketSvg}
      ${hairBack}
      <!-- Oyoqlar & Etiklar -->
      <rect x="41" y="86" width="12" height="22" rx="5" fill="${pantsColor}"/>
      <rect x="57" y="86" width="12" height="22" rx="5" fill="${pantsColor}"/>
      <rect x="38" y="104" width="16" height="9" rx="4.5" fill="#0f172a"/>
      <rect x="56" y="104" width="16" height="9" rx="4.5" fill="#0f172a"/>
      <!-- Qo'llar & Yenglar -->
      <rect x="23" y="57" width="13" height="27" rx="6" transform="rotate(14 29 57)" fill="${suitMain}" stroke="#ffffff" stroke-width="1.5"/>
      <circle cx="25" cy="84" r="5" fill="#fed7aa"/>
      <rect x="74" y="57" width="13" height="27" rx="6" transform="rotate(-14 81 57)" fill="${suitMain}" stroke="#ffffff" stroke-width="1.5"/>
      <circle cx="85" cy="84" r="5" fill="#fed7aa"/>
      <!-- Tana / Kiyim -->
      <rect x="35" y="53" width="40" height="39" rx="13" fill="${suitMain}" stroke="#ffffff" stroke-width="2"/>
      <rect x="35" y="80" width="40" height="6" rx="2" fill="${suitAccent}" opacity="0.9"/>
      <circle cx="55" cy="68" r="7.5" fill="#fde047" stroke="#ffffff" stroke-width="1.3"/>
      <text x="55" y="71.5" text-anchor="middle" font-size="9" font-weight="900" fill="#78350f">${age || 8}</text>
      <!-- Bo'yin va Bosh -->
      <rect x="49" y="46" width="12" height="10" rx="4" fill="#fed7aa"/>
      <circle cx="36" cy="35" r="4" fill="#fed7aa"/><circle cx="74" cy="35" r="4" fill="#fed7aa"/>
      <circle cx="55" cy="34" r="19" fill="#fed7aa" stroke="#fdba74" stroke-width="1.5"/>
      ${hairFront}
      <circle cx="42" cy="39" r="3" fill="#fda4af" opacity="0.5"/>
      <circle cx="68" cy="39" r="3" fill="#fda4af" opacity="0.5"/>
      ${glassesSvg}
      <path d="M48 42 Q55 47 62 42" fill="none" stroke="#991b1b" stroke-width="2.2" stroke-linecap="round"/>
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
  if (typeof stopMarsWorkout === "function") stopMarsWorkout(false);
  if (typeof closeCareerVideo === "function") closeCareerVideo();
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

/* ==================== URAN INGLIZ TILI (BEGINNER / ELEMENTARY MAVZULAR + LUG'AT + TARJIMON) ==================== */
let uranTab = "beginner";
let uranSelectedTopic = null;

const URAN_TOPICS = {
  beginner: [
    {
      id: "beg_alphabet",
      icon: "🔤",
      title: "1. Alifbo (Alphabet)",
      sub: "A – Z va ilk so‘zlar",
      words: [
        { en: "Apple", uz: "Olma" },
        { en: "Ball", uz: "Koptok" },
        { en: "Cat", uz: "Mushuk" },
        { en: "Dog", uz: "Kuchuk" },
        { en: "Egg", uz: "Tuxum" },
        { en: "Fish", uz: "Baliq" },
        { en: "Sun", uz: "Quyosh" },
        { en: "Star", uz: "Yulduz" }
      ]
    },
    {
      id: "beg_animals",
      icon: "🐾",
      title: "2. Hayvonlar (Animals)",
      sub: "Sher, fil, quyon va qushlar",
      words: [
        { en: "Lion", uz: "Sher" },
        { en: "Elephant", uz: "Fil" },
        { en: "Rabbit", uz: "Quyon" },
        { en: "Bird", uz: "Qush" },
        { en: "Horse", uz: "Ot" },
        { en: "Monkey", uz: "Maymun" },
        { en: "Butterfly", uz: "Kapalak" },
        { en: "Bear", uz: "Ayiq" }
      ]
    },
    {
      id: "beg_family",
      icon: "👨‍👩‍👧‍👦",
      title: "3. Oila (My Family)",
      sub: "Ona, ota, aka va opa",
      words: [
        { en: "Mother", uz: "Ona" },
        { en: "Father", uz: "Ota" },
        { en: "Brother", uz: "Aka / Uka" },
        { en: "Sister", uz: "Opa / Singil" },
        { en: "Grandmother", uz: "Buvi" },
        { en: "Grandfather", uz: "Bobo" },
        { en: "I love my family!", uz: "Men oilamni yaxshi ko‘raman!" }
      ]
    },
    {
      id: "beg_colors",
      icon: "🎨",
      title: "4. Ranglar va Sonlar",
      sub: "Qizil, ko‘k va 1–10 sonlar",
      words: [
        { en: "Red", uz: "Qizil" },
        { en: "Blue", uz: "Ko‘k" },
        { en: "Yellow", uz: "Sariq" },
        { en: "Green", uz: "Yashil" },
        { en: "One, Two, Three", uz: "Bir, Ikki, Uch" },
        { en: "Four, Five, Ten", uz: "To‘rt, Besh, O‘n" }
      ]
    },
    {
      id: "beg_food",
      icon: "🍎",
      title: "5. Meva va Ovqatlar",
      sub: "Shirin mevalar va ichimliklar",
      words: [
        { en: "Banana", uz: "Banan" },
        { en: "Water", uz: "Suv" },
        { en: "Bread", uz: "Non" },
        { en: "Milk", uz: "Sut" },
        { en: "Honey", uz: "Asal" },
        { en: "Strawberry", uz: "Qulupnay" }
      ]
    }
  ],
  elementary: [
    {
      id: "el_verbs",
      icon: "🏃",
      title: "1. Kundalik harakatlar",
      sub: "O‘qish, o‘ynash, yugurish",
      words: [
        { en: "Wake up early", uz: "Erta uyg‘onmoq" },
        { en: "Read a book", uz: "Kitob o‘qimoq" },
        { en: "Write a story", uz: "Hikoya yozmoq" },
        { en: "Play football", uz: "Futbol o‘ynamoq" },
        { en: "Help friends", uz: "Do‘stlarga yordam bermoq" }
      ]
    },
    {
      id: "el_space",
      icon: "🪐",
      title: "2. Koinot va Tabiat",
      sub: "Sayyoralar, oy va yulduzlar",
      words: [
        { en: "Earth is our home planet.", uz: "Yer — bizning uy sayyoramiz." },
        { en: "The Moon shines at night.", uz: "Oy tunda porlaydi." },
        { en: "Astronauts fly in rockets.", uz: "Kosmonavtlar raketada uchadi." },
        { en: "Protect our green nature.", uz: "Yashil tabiatimizni asrang." }
      ]
    },
    {
      id: "el_dialog",
      icon: "💬",
      title: "3. Savol va Dialoglar",
      sub: "Muloqot va xushmuomalalik",
      words: [
        { en: "How are you today?", uz: "Bugun ahvolingiz qalay?" },
        { en: "Where do you live?", uz: "Qayerda yashaysiz?" },
        { en: "Can you help me, please?", uz: "Iltimos, menga yordam bera olasizmi?" },
        { en: "Thank you very much!", uz: "Katta rahmat!" }
      ]
    },
    {
      id: "el_school",
      icon: "🏫",
      title: "4. Maktab va Fanlar",
      sub: "Darslar, bilim va orzular",
      words: [
        { en: "I like mathematics and English.", uz: "Men matematika va ingliz tilini yaxshi ko‘raman." },
        { en: "My teacher is very kind.", uz: "Mening ustozim juda mehribon." },
        { en: "I want to be a scientist.", uz: "Men olim bo‘lishni xohlayman." },
        { en: "Open your notebook, please.", uz: "Iltimos, daftaringizni oching." }
      ]
    }
  ]
};

function getSavedWords() {
  try { return JSON.parse(localStorage.getItem(COSMOS_STORAGE.SAVED_WORDS) || "[]"); } catch (e) { return []; }
}

function saveWordToBank() {}
function saveWordFromEl() {}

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

function renderUranView() {
  document.querySelectorAll("#uranTabs .tab-pill").forEach(b => b.classList.toggle("active", b.dataset.tab === uranTab));
  renderUranBody();
}

function setUranTab(tab) {
  uranTab = tab;
  uranSelectedTopic = null;
  if (typeof playMagicSound === "function") playMagicSound("tap");
  renderUranView();
}

function openUranTopic(topicId) {
  uranSelectedTopic = topicId;
  renderUranBody();
}

function renderUranBody() {
  const body = document.getElementById("uranBody");
  if (!body) return;

  if (uranTab === "beginner" || uranTab === "elementary") {
    const topics = URAN_TOPICS[uranTab] || [];
    if (!uranSelectedTopic) {
      body.innerHTML = `
        <div class="topic-cards-grid">
          ${topics.map(t => `
            <button class="topic-card-btn" onclick="openUranTopic('${t.id}')">
              <div class="topic-card-ico">${t.icon}</div>
              <b>${t.title}</b>
              <span>${t.sub}</span>
            </button>`).join("")}
        </div>
      `;
      return;
    }
    const topic = topics.find(t => t.id === uranSelectedTopic) || topics[0];
    body.innerHTML = `
      <div style="display:flex;align-items:center;justify-content:space-between;gap:8px;">
        <button class="sub-back-btn" onclick="openUranTopic(null)">← Mavzularga</button>
        <b style="font-size:13.5px;">${topic.icon} ${topic.title}</b>
      </div>
      ${topic.words.map(w => `
        <div class="word-row-card">
          <div style="min-width:0;">
            <div class="lesson-en" style="font-size:15px;">${attrEsc(w.en)}</div>
            <div class="lesson-uz" style="font-size:12.5px;">${attrEsc(w.uz)}</div>
          </div>
          <button class="word-speak-btn" data-speak="${attrEsc(w.en)}" onclick="speakWordFromEl(this)">🔊 Eshitish</button>
        </div>`).join("")}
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
          <button class="cosmos-btn cosmos-btn-blue" onclick="searchOnlineDict()">🔍</button>
        </div>
        <div id="uranOnlineResult"></div>
      </div>
      <div id="uranDictList" style="display:flex;flex-direction:column;gap:8px;">
        ${renderDictCards(filtered)}
      </div>
    `;
    return;
  }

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
      <button class="cosmos-btn cosmos-btn-blue" onclick="runInlineUranTranslate()">🌐 Tarjima qilish va eshitish</button>
      <div id="uranTrOut"></div>
    </div>
  `;
}

function renderDictCards(list) {
  if (!list.length) {
    return `<div class="sub-panel"><p style="font-size:13px;">Topilmadi — 🔍 tugmasini bosing, darhol tarjima qilib eshittiraman!</p></div>`;
  }
  return list.map(v => `
    <div class="word-row-card">
      <div style="min-width:0;">
        <div class="lesson-en" style="font-size:15px;">${v.icon || "📘"} ${attrEsc(v.en)} <span style="font-size:11px;color:#64748b;font-weight:600;">[${attrEsc(v.tr)}]</span></div>
        <div class="lesson-uz" style="font-size:12.5px;">${attrEsc(v.uz)}</div>
      </div>
      <button class="word-speak-btn" data-speak="${attrEsc(v.en)}" onclick="speakWordFromEl(this)">🔊 Eshitish</button>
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

/* ==================== NEPTUN KATTA DARAXT (EMOJILAR DARAXTDA OSILGAN) + SAQLANGAN XABARLAR ==================== */
const DEFAULT_MOODS = [
  { emoji: "😊", label: "Xursand", leaf: "#22c55e", pos: [26, 36], ask: "😊 Juda zo‘r! Bugun seni nima bunchalik xursand qildi? Yozib qo‘y!", reply: "Tabassuming daraxtni ham gullatib yubordi! Yozgan xabaring saqlandi! 💚" },
  { emoji: "😢", label: "Xafa", leaf: "#38bdf8", pos: [50, 22], ask: "😢 Nega xafa bo‘lding, aziz do‘stim? Nima bo‘ldi? Shu yerga yoz!", reply: "Xafa bo‘lma, do‘stim — men doim yoningdaman! Nima bo‘lganini yozganing uchun rahmat. 💙" },
  { emoji: "😡", label: "Jahldor", leaf: "#f97316", pos: [74, 36], ask: "😡 Nima jahlingni chiqardi? Chuqur nafas olib yozib qo‘y!", reply: "Chuqur nafas olamiz... Ichdagini yozib bo‘lishish yengillashtiradi! 🧡" },
  { emoji: "🤩", label: "Quvnoq", leaf: "#eab308", pos: [22, 57], ask: "🤩 Ajoyib kayfiyat! Qanday qiziqarli voqea bo‘ldi?", reply: "Bu energiyang koinotga ham yetadi! Barakalla! ⭐" },
  { emoji: "😴", label: "Charchoq", leaf: "#818cf8", pos: [50, 49], ask: "😴 Bugun ko‘p harakat qildingmi? Nima charchatdi?", reply: "Biroz dam olib, suv ichib ol! Seni tushunaman. 💜" },
  { emoji: "😰", label: "Xavotir", leaf: "#14b8a6", pos: [78, 57], ask: "😰 Nimadan xavotirlanyapsan? Menga yozib ber — birga hal qilamiz!", reply: "Qo‘rqma, do‘stim! Har bir muammoning yechimi bor. 🩵" }
];
const EXTRA_STICKER_BANK = ["🥳", "😎", "🤗", "🥺", "😌", "😭", "🤯", "😇", "🥹", "🫶", "🌈", "🍀"];
let selectedMoodIdx = 0;

function getMoodButtons() {
  try {
    const raw = JSON.parse(localStorage.getItem(COSMOS_STORAGE.MOOD_EMOJIS) || "null");
    if (Array.isArray(raw) && raw.length === DEFAULT_MOODS.length) {
      return DEFAULT_MOODS.map((d, i) => ({ ...d, emoji: raw[i].emoji || d.emoji }));
    }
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
  renderNeptunView();
}

function renderInteractiveMoodTree(leafColor, moods, activeIdx) {
  const fruitsHtml = moods.map((m, i) => `
    <button class="tree-fruit-btn ${i === activeIdx ? "active" : ""}" style="left:${m.pos[0]}%;top:${m.pos[1]}%;" onclick="pickMood(${i})">
      ${m.emoji}
      <span>${m.label}</span>
    </button>`).join("");

  return `
    <svg viewBox="0 0 300 245" xmlns="http://www.w3.org/2000/svg">
      <ellipse cx="150" cy="228" rx="88" ry="12" fill="rgba(14,116,144,0.18)"/>
      <path d="M132 224 Q138 175 135 128 L165 128 Q162 175 168 224 Z" fill="#854d0e"/>
      <path d="M142 155 L92 115 L102 104 L148 138 Z" fill="#854d0e"/>
      <path d="M158 155 L208 115 L198 104 L152 138 Z" fill="#854d0e"/>
      <circle cx="150" cy="78" r="64" fill="${leafColor}" opacity="0.92"/>
      <circle cx="88" cy="108" r="48" fill="${leafColor}" opacity="0.88"/>
      <circle cx="212" cy="108" r="48" fill="${leafColor}" opacity="0.88"/>
      <circle cx="118" cy="48" r="38" fill="#ffffff" opacity="0.16"/>
      <circle cx="182" cy="52" r="34" fill="#ffffff" opacity="0.12"/>
    </svg>
    ${fruitsHtml}
    <button class="tree-swap-mini" onclick="swapMoodEmojis()" title="Boshqa emojilar">🔄 Almashtirish</button>`;
}

function pickMood(idx) {
  selectedMoodIdx = idx;
  const moods = getMoodButtons();
  const m = moods[idx] || moods[0];
  const treeBox = document.getElementById("neptunTreeStage");
  if (treeBox) treeBox.innerHTML = renderInteractiveMoodTree(m.leaf, moods, selectedMoodIdx);
  const badge = document.getElementById("neptunPromptBadge");
  if (badge) badge.textContent = m.ask;
  const inp = document.getElementById("neptunMoodInput");
  if (inp) {
    inp.placeholder = m.ask;
    inp.focus();
  }
  const replyEl = document.getElementById("neptunAiCareBox");
  if (replyEl) replyEl.innerHTML = `<b>🌳 Kayfiyat Daraxti (${m.emoji} ${m.label}):</b><br>${m.ask}`;
}

async function sendMoodNoteToTree() {
  const inp = document.getElementById("neptunMoodInput");
  const txt = (inp?.value || "").trim();
  const moods = getMoodButtons();
  const m = moods[selectedMoodIdx] || moods[0];
  const careBox = document.getElementById("neptunAiCareBox");
  if (!txt) {
    showCosmosToast("Iltimos, nega bunday his qilayotganingizni qisqacha yozing! ✍️");
    inp?.focus();
    return;
  }
  inp.value = "";
  if (careBox) careBox.innerHTML = `<i>🌳 Xabaringiz saqlanmoqda...</i>`;

  const logs = JSON.parse(localStorage.getItem(COSMOS_STORAGE.MOOD_LOG) || "[]");
  logs.unshift({ emoji: m.emoji, label: m.label, text: txt, time: new Date().toLocaleTimeString([], { hour: "2-digit", minute: "2-digit" }) });
  localStorage.setItem(COSMOS_STORAGE.MOOD_LOG, JSON.stringify(logs.slice(0, 15)));
  renderMoodHistoryList();

  const prompt = `Bola Neptun Kayfiyat Daraxtida o'z his-tuyg'usini bildirdi. Tanlagan emojisi: ${m.emoji} (${m.label}). Bolaning yozgan gapi: "${txt}". Agar xafa yoki ranjigan bo'lsa, albatta "Nega xafa bo'lding, nima bo'ldi?" deb mehr bilan so'rab, ko'nglini ko'tarib javob ber.`;
  if (typeof fetchAntigravityChat === "function") {
    const res = await fetchAntigravityChat(prompt);
    if (res && res.reply) {
      if (careBox) careBox.innerHTML = `<b>🌳 Kayfiyat Daraxti javobi:</b><br>${typeof escapeHtml === "function" ? escapeHtml(res.reply) : res.reply}`;
      if (res.audioDataUrl && typeof playStudioAudio === "function") playStudioAudio(res.audioDataUrl);
      else if (typeof speakCustomText === "function") speakCustomText(res.reply);
      addCoins(10, "His-tuyg‘ularingiz saqlandi!");
      return;
    }
  }
  if (careBox) careBox.innerHTML = `<b>🌳 Daraxt javobi:</b><br>${m.reply}`;
  addCoins(10, "Kayfiyat daraxtiga saqlandi!");
}

function renderMoodHistoryList() {
  const box = document.getElementById("neptunHistoryList");
  if (!box) return;
  const logs = JSON.parse(localStorage.getItem(COSMOS_STORAGE.MOOD_LOG) || "[]");
  box.innerHTML = logs.length === 0
    ? `<p class="sub-muted" style="font-size:12px;margin-top:4px;">Hozircha saqlangan xabar yo‘q.</p>`
    : logs.slice(0, 8).map(l => `
      <div style="font-size:12.5px;padding:7px 10px;border-radius:11px;background:rgba(6,182,212,0.10);margin-top:6px;">
        ${l.emoji} <b>${l.label}</b>: "${typeof escapeHtml === "function" ? escapeHtml(l.text) : l.text}" <span style="opacity:0.6;">(${l.time})</span>
      </div>`).join("");
}

function renderNeptunView() {
  const moods = getMoodButtons();
  const cur = moods[selectedMoodIdx] || moods[0];
  const treeBox = document.getElementById("neptunTreeStage");
  if (treeBox) treeBox.innerHTML = renderInteractiveMoodTree(cur.leaf, moods, selectedMoodIdx);
  const badge = document.getElementById("neptunPromptBadge");
  if (badge) badge.textContent = cur.ask;
  renderMoodHistoryList();
}

/* ==================== MARS HAQIQIY HARAKATLANUVCHI SPORT MURABBIYI ==================== */
const MARS_MOVES = [
  { cls: "coach-anim-arms-up", title: "1-mashq: Qo‘llarni tepaga cho‘zish", say: "Men bunday qilaman — qo‘llaringni tepaga baland ko‘tarib chuqur nafas ol!" },
  { cls: "coach-anim-jump", title: "2-mashq: O‘tirib-turish (Squat)", say: "Endi men kabi o‘tirib-turamiz! Tizzalarni bukib yana tik turamiz, barakalla!" },
  { cls: "coach-anim-run", title: "3-mashq: Tez joyida yugurish", say: "Endi joyimizda chaqqon yuguramiz! Qo‘l va oyoqlarni baravar harakatlantir!" },
  { cls: "coach-anim-stretch", title: "4-mashq: Gavdani cho‘zish", say: "Ajoyib! Endi gavdani o‘ngga va chapga sekin egib dam olamiz!" }
];
let marsTimer = null;
let marsRunning = false;

function renderMarsView() {
  stopMarsWorkout(false);
}

function toggleMarsWorkout() {
  if (marsRunning) {
    stopMarsWorkout(true);
  } else {
    startMarsWorkout();
  }
}

function _updateMarsToggleBtn() {
  const btn = document.getElementById("marsToggleBtn");
  if (!btn) return;
  if (marsRunning) {
    btn.textContent = "⏹ To‘xtatish";
    btn.style.background = "linear-gradient(135deg, #475569, #1e293b)";
  } else {
    btn.textContent = "▶️ Boshlash (+20 🪙)";
    btn.style.background = "linear-gradient(135deg, #ef4444, #b91c1c)";
  }
}

function startMarsWorkout() {
  if (marsRunning) return;
  marsRunning = true;
  _updateMarsToggleBtn();
  let step = 0;

  const runStep = () => {
    if (!marsRunning || step >= MARS_MOVES.length) {
      stopMarsWorkout(false);
      const st = document.getElementById("marsCoachTitle");
      if (st) st.textContent = "🏆 Ajoyib! Barcha mashqlarni bajardik!";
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

function stopMarsWorkout(stopVoice = true) {
  marsRunning = false;
  clearInterval(marsTimer);
  _updateMarsToggleBtn();
  if (stopVoice && typeof stopAllSpeech === "function") stopAllSpeech(false);
  const svg = document.getElementById("marsCoachSvg");
  if (svg) svg.setAttribute("class", "mars-coach-svg");
  const cnt = document.getElementById("marsCountdown");
  if (cnt) cnt.textContent = "Tayyor! Boshlashni bosing 🏃";
}

/* ==================== KUTUBXONA — MUQOVALI KITOBLAR (O'ZBEKCHA, INGLIZCHA, RUSCHA) ==================== */
let libraryLangFilter = "all";
const LIBRARY_BOOKS = [
  {
    id: "book_ulugbek",
    lang: "uz",
    tag: "🇺🇿 O‘zbekcha",
    coverBg: "linear-gradient(135deg, #1e3a8a, #3b82f6)",
    emoji: "🔭",
    title: "Mirzo Ulug‘bek va Yulduzlar",
    summary: "1018 ta yulduzni sanagan buyuk olim haqida",
    text: "Bundan qariyb olti yuz yil avval Samarqandda Mirzo Ulug‘bek ismli buyuk olim yashagan. U bolaligidan osmonga qarab: Yulduzlar nega miltillaydi, sayyoralar qayerga uchadi, deb o‘ylardi. Katta bo‘lgach, u ulkan rasadxona qurdi va o‘sha davrning eng aniq yulduzlar xaritasini yaratdi."
  },
  {
    id: "book_xorazmiy",
    lang: "uz",
    tag: "🇺🇿 O‘zbekcha",
    coverBg: "linear-gradient(135deg, #d97706, #f59e0b)",
    emoji: "🧮",
    title: "Al-Xorazmiy va Algoritm Siri",
    summary: "Kompyuterlar tili — Algoritm qanday tug‘ilgan?",
    text: "Siz hozir ishlatayotgan telefon va kompyuterlarning barchasi Algoritm qoidalari asosida ishlaydi. Bu so‘z bizning buyuk ajdodimiz Muhammad ibn Muso al-Xorazmiy nomidan kelib chiqqan! Al-Xorazmiy nol raqamini hamda Algebra fanini dunyoga tanitgan."
  },
  {
    id: "book_fox",
    lang: "uz",
    tag: "🇺🇿 O‘zbekcha",
    coverBg: "linear-gradient(135deg, #059669, #34d399)",
    emoji: "🦊",
    title: "Zukko Tulkicha va Sehrli Kitob",
    summary: "O‘rmondagi tillo kitob siri haqida ertak",
    text: "Bir kuni kichik Zukko tulkicha o‘rmon chetida yaltirab turgan sehrli kitobni topib oldi. Kitobni ochsa, har bir sahifada savol yozilgan ekan. Tulkicha har safar to‘g‘ri javob topsa, o‘rmondagi barcha daraxtlar kumush chiroqdek porlab ketar ekan!"
  },
  {
    id: "book_en_astronaut",
    lang: "en",
    tag: "🇬🇧 English",
    coverBg: "linear-gradient(135deg, #4338ca, #818cf8)",
    emoji: "🚀",
    title: "The Little Astronaut and the Moon",
    summary: "Inglizcha kosmik sarguzasht hikoyasi",
    text: "One night, little Leo built a silver rocket in his room. Whoosh! He flew past shining stars and landed softly on the smiling Moon. The Moon said: Keep reading books, Leo, because knowledge is the fastest rocket in the universe!"
  },
  {
    id: "book_en_lion",
    lang: "en",
    tag: "🇬🇧 English",
    coverBg: "linear-gradient(135deg, #ea580c, #fb923c)",
    emoji: "🦁",
    title: "Leo the Curious Lion",
    summary: "Qiziquvchan shervacha haqida inglizcha ertak",
    text: "In a sunny green forest lived a young lion named Leo. Every morning he asked his friends new questions: Why is the sky blue? How do birds sing? By sharing kindness and learning together, Leo became the wisest and happiest friend in the forest."
  },
  {
    id: "book_en_apple",
    lang: "en",
    tag: "🇬🇧 English",
    coverBg: "linear-gradient(135deg, #dc2626, #f43f5e)",
    emoji: "🍎",
    title: "The Magic Apple Tree",
    summary: "Do‘stlik va sabr haqida inglizcha hikoya",
    text: "A kind little girl watered a tiny apple tree every morning. Soon the tree grew tall and gave golden apples to all the children in the village. She learned that patience and daily care make every dream bloom."
  },
  {
    id: "book_ru_cosmos",
    lang: "ru",
    tag: "🇷🇺 Русский",
    coverBg: "linear-gradient(135deg, #0f172a, #2563eb)",
    emoji: "🌌",
    title: "Маленький Космонавт и Звёзды",
    summary: "Yulduzlar haqida ruscha qiziqarli hikoya",
    text: "Жил-был любознательный мальчик по имени Тимур. Каждую ночь он смотрел на звёздное небо и мечтал увидеть восемь планет. Однажды добрая звезда подарила ему волшебный телескоп знаний — и с тех пор каждое новое слово приближало его к мечте!"
  },
  {
    id: "book_ru_fox",
    lang: "ru",
    tag: "🇷🇺 Русский",
    coverBg: "linear-gradient(135deg, #7c3aed, #c084fc)",
    emoji: "🦉",
    title: "Умный Лисёнок и Лесная Школа",
    summary: "O‘rmon maktabi haqida ruscha ertak",
    text: "В солнечном лесу открылась школа для зверят. Рыжий лисёнок очень любил читать сказки и решать задачки на планете Сатурн. Когда бельчонок забыл правило счёта, лисёнок с улыбкой помог другу — ведь знания становятся больше, когда ими делишься!"
  },
  {
    id: "book_ru_robot",
    lang: "ru",
    tag: "🇷🇺 Русский",
    coverBg: "linear-gradient(135deg, #0891b2, #22d3ee)",
    emoji: "🤖",
    title: "Сказка о Добром Роботе",
    summary: "Mehribon robot Bip haqida ruscha hikoya",
    text: "Маленький робот Бип умел говорить на узбекском, английском и русском языках. Каждое утро он делал зарядку на Марсе и читал книги друзьям. Робот знал главный секрет: доброе слово и двадцать минут учёбы каждый день творят настоящие чудеса!"
  }
];
let currentBookObj = null;

function setLibraryLang(langCode) {
  libraryLangFilter = langCode || "all";
  renderLibraryView();
}

function closeBookReader() {
  currentBookObj = null;
  if (typeof stopAllSpeech === "function") stopAllSpeech(false);
  renderLibraryView();
}

function renderLibraryView() {
  document.querySelectorAll("#libraryLangTabs .tab-pill").forEach(b => b.classList.toggle("active", b.dataset.lang === libraryLangFilter));
  const listEl = document.getElementById("libraryBookList");
  const readerEl = document.getElementById("libraryReaderBox");
  const homeEl = document.getElementById("libraryHomeContent");
  if (readerEl) readerEl.style.display = currentBookObj ? "flex" : "none";
  if (homeEl) homeEl.style.display = currentBookObj ? "none" : "flex";
  if (!listEl) return;
  const done = JSON.parse(localStorage.getItem(COSMOS_STORAGE.COMPLETED_BOOKS) || "[]");
  const visible = libraryLangFilter === "all" ? LIBRARY_BOOKS : LIBRARY_BOOKS.filter(b => b.lang === libraryLangFilter);
  listEl.innerHTML = visible.map(b => {
    const isRead = done.includes(b.id);
    return `
      <button class="book-cover-card" onclick="openBookReader('${b.id}')">
        <div class="book-cover-art" style="background:${b.coverBg};">
          <span class="book-lang-tag">${b.tag} ${isRead ? "✅" : ""}</span>
          <span class="book-cover-emo">${b.emoji}</span>
        </div>
        <div class="book-cover-meta">
          <b>${b.title}</b>
          <span>${b.summary}</span>
        </div>
      </button>`;
  }).join("");
}

function openBookReader(bookId) {
  const b = LIBRARY_BOOKS.find(x => x.id === bookId);
  if (!b) return;
  currentBookObj = b;
  renderLibraryView();
  const banner = document.getElementById("readerCoverBanner");
  if (banner) {
    banner.style.background = b.coverBg || "linear-gradient(135deg,#f59e0b,#ea580c)";
    banner.innerHTML = `<span class="book-lang-tag">${b.tag}</span><span class="book-cover-emo">${b.emoji || "📖"}</span>`;
  }
  document.getElementById("readerTitle").textContent = b.title;
  document.getElementById("readerBody").textContent = b.text;
}

function listenBookNow(bookId) {
  const b = bookId ? LIBRARY_BOOKS.find(x => x.id === bookId) : currentBookObj;
  if (!b) return;
  if (!currentBookObj || currentBookObj.id !== b.id) openBookReader(b.id);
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
  closeBookReader();
}

async function generateAiStoryInLibrary() {
  const topic = (document.getElementById("aiStoryTopicInput")?.value || "").trim() || "Kichik kosmonavt va aqlli robot";
  const storyLang = document.getElementById("aiStoryLangSelect")?.value || "uz";
  currentBookObj = {
    id: "ai_custom_" + Date.now(),
    lang: storyLang,
    tag: storyLang === "en" ? "🇬🇧 English AI" : (storyLang === "ru" ? "🇷🇺 Русский AI" : "🇺🇿 O‘zbek AI"),
    coverBg: "linear-gradient(135deg, #7c3aed, #ec4899)",
    emoji: "✨",
    title: topic,
    text: "Alloma AI hikoya yozmoqda... ⏳"
  };
  renderLibraryView();
  const banner = document.getElementById("readerCoverBanner");
  if (banner) {
    banner.style.background = currentBookObj.coverBg;
    banner.innerHTML = `<span class="book-lang-tag">${currentBookObj.tag}</span><span class="book-cover-emo">✨</span>`;
  }
  document.getElementById("readerTitle").textContent = topic;
  document.getElementById("readerBody").textContent = "Alloma AI hikoya yozmoqda... ⏳";

  const prompt = storyLang === "en"
    ? `Write a short, inspiring, magical children's story in simple clear English about "${topic}" for kids aged 7-11. Write ONLY in English.`
    : (storyLang === "ru"
      ? `Напиши короткую добрую и увлекательную детскую сказку на русском языке на тему "${topic}" для детей 7–11 лет. Пиши только на русском языке.`
      : `Menga "${topic}" mavzusida bolalar uchun qiziqarli, ibratli va sehrli kichik hikoya yozib ber!`);
  if (typeof fetchAntigravityChat === "function") {
    const res = await fetchAntigravityChat(prompt);
    if (res && res.reply) {
      currentBookObj.text = res.reply;
      document.getElementById("readerBody").textContent = res.reply;
      if (res.audioDataUrl && typeof playStudioAudio === "function") playStudioAudio(res.audioDataUrl);
      else if (typeof speakCustomText === "function") speakCustomText(res.reply, null, storyLang);
      addCoins(15, "Yangi AI hikoya yaratildi!");
    }
  }
}

/* ==================== SATURN — MATEMATIKA & GEOMETRIYA ==================== */
let saturnAnswer = 0;
let saturnTopic = "math";

function setSaturnTopic(topic) {
  saturnTopic = topic || "math";
  renderSaturnView();
}

function renderSaturnView() {
  document.querySelectorAll("#saturnTopicTabs .tab-pill").forEach(b => b.classList.toggle("active", b.dataset.topic === saturnTopic));
  const box = document.getElementById("saturnQuizBox");
  if (!box) return;
  const age = (typeof selectedChildAge !== "undefined" && selectedChildAge) ? selectedChildAge : 8;

  if (saturnTopic === "geom") {
    const shapes = [
      () => {
        const s = 3 + Math.floor(Math.random() * 7);
        saturnAnswer = s * 4;
        return {
          title: `Kvadratning tomoni ${s} sm. Perimetrini toping (4 × tomon):`,
          svg: `<svg width="140" height="110" viewBox="0 0 140 110"><rect x="35" y="18" width="70" height="70" fill="#fef3c7" stroke="#d97706" stroke-width="3" rx="4"/><text x="70" y="13" text-anchor="middle" font-size="12" font-weight="bold" fill="#b45309">${s} sm</text><text x="116" y="56" font-size="12" font-weight="bold" fill="#b45309">${s} sm</text></svg>`
        };
      },
      () => {
        const a = 4 + Math.floor(Math.random() * 6);
        const b = 2 + Math.floor(Math.random() * 5);
        saturnAnswer = a * b;
        return {
          title: `To‘g‘ri to‘rtburchakning bo‘yi ${a} sm, eni ${b} sm. Yuzini toping (${a} × ${b}):`,
          svg: `<svg width="150" height="105" viewBox="0 0 150 105"><rect x="25" y="22" width="100" height="58" fill="#dbeafe" stroke="#2563eb" stroke-width="3" rx="4"/><text x="75" y="16" text-anchor="middle" font-size="12" font-weight="bold" fill="#1d4ed8">${a} sm</text><text x="132" y="55" font-size="12" font-weight="bold" fill="#1d4ed8">${b} sm</text></svg>`
        };
      },
      () => {
        const x = 3 + Math.floor(Math.random() * 7);
        const y = 3 + Math.floor(Math.random() * 7);
        const z = 4 + Math.floor(Math.random() * 7);
        saturnAnswer = x + y + z;
        return {
          title: `Uchburchak tomonlari ${x} sm, ${y} sm va ${z} sm. Perimetrini toping:`,
          svg: `<svg width="145" height="110" viewBox="0 0 145 110"><polygon points="72,15 22,92 122,92" fill="#dcfce7" stroke="#16a34a" stroke-width="3"/><text x="38" y="52" font-size="12" font-weight="bold" fill="#15803d">${x}</text><text x="103" y="52" font-size="12" font-weight="bold" fill="#15803d">${y}</text><text x="72" y="106" text-anchor="middle" font-size="12" font-weight="bold" fill="#15803d">${z} sm</text></svg>`
        };
      },
      () => {
        const r = 2 + Math.floor(Math.random() * 8);
        saturnAnswer = r * 2;
        return {
          title: `Aylananing radiusi ${r} sm. Diametri necha sm? (2 × radius):`,
          svg: `<svg width="130" height="110" viewBox="0 0 130 110"><circle cx="65" cy="55" r="40" fill="#fce7f3" stroke="#db2777" stroke-width="3"/><line x1="65" y1="55" x2="105" y2="55" stroke="#be185d" stroke-width="2.5"/><circle cx="65" cy="55" r="3.5" fill="#be185d"/><text x="84" y="49" text-anchor="middle" font-size="11" font-weight="bold" fill="#9d174d">r=${r}</text></svg>`
        };
      }
    ];
    const q = shapes[Math.floor(Math.random() * shapes.length)]();
    box.innerHTML = `
      <div style="text-align:center;">${q.svg}</div>
      <div style="font-size:14.5px;font-weight:800;margin:6px 0;">📐 ${q.title}</div>
      <div style="display:flex;gap:8px;margin-top:8px;">
        <input id="saturnAnsInput" type="number" class="cosmos-input" placeholder="Javobni yozing...">
        <button class="cosmos-btn" onclick="checkSaturnAnswer()">Tekshirish</button>
      </div>
      <div id="saturnFeedback" style="font-size:13px;font-weight:700;margin-top:8px;"></div>`;
    return;
  }

  const maxN = age <= 8 ? 15 : 40;
  const a = 3 + Math.floor(Math.random() * maxN);
  const b = 2 + Math.floor(Math.random() * (age <= 8 ? 10 : 20));
  const useMul = age >= 9 && Math.random() > 0.5;
  saturnAnswer = useMul ? (a % 12 + 2) * (b % 9 + 2) : a + b;
  const expr = useMul ? `${a % 12 + 2} × ${b % 9 + 2} = ?` : `${a} + ${b} = ?`;
  box.innerHTML = `
    <div style="font-size:26px;font-weight:900;color:#d97706;margin:8px 0;">🔢 ${expr}</div>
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
    setTimeout(renderSaturnView, 1100);
  } else {
    if (fb) fb.innerHTML = `<span style="color:#d97706;">Yana bir bor urinib ko‘ring, kichik alloma! 💡</span>`;
  }
}

/* ==================== YUPITER — KUN REJASI VA INTIZOM ==================== */
const DEFAULT_YUPITER_TASKS = [
  { id: "yt1", text: "📚 20 daqiqa kitob o‘qish", done: false },
  { id: "yt2", text: "🇬🇧 5 ta yangi inglizcha so‘z yodlash", done: false },
  { id: "yt3", text: "🏃 Marsda sport mashqi bajarish", done: false },
  { id: "yt4", text: "🔢 5 ta matematika misoli yechish", done: false }
];
let yupiterTimer = null;
let yupiterSec = 20 * 60;

function getYupiterTasks() {
  try {
    const raw = JSON.parse(localStorage.getItem("alloma_yupiter_tasks") || "null");
    if (Array.isArray(raw) && raw.length) return raw;
  } catch (e) {}
  return DEFAULT_YUPITER_TASKS;
}

function toggleYupiterTask(tid) {
  const tasks = getYupiterTasks().map(t => {
    if (t.id === tid) {
      const next = !t.done;
      if (next) addCoins(10, "Kun vazifasi bajarildi!");
      return { ...t, done: next };
    }
    return t;
  });
  localStorage.setItem("alloma_yupiter_tasks", JSON.stringify(tasks));
  renderYupiterView();
}

function addYupiterTask() {
  const inp = document.getElementById("yupiterNewTaskInput");
  const txt = (inp?.value || "").trim();
  if (!txt) return;
  const tasks = getYupiterTasks();
  tasks.unshift({ id: "yt_" + Date.now(), text: txt, done: false });
  localStorage.setItem("alloma_yupiter_tasks", JSON.stringify(tasks.slice(0, 15)));
  inp.value = "";
  renderYupiterView();
}

function renderYupiterView() {
  const listBox = document.getElementById("yupiterTaskList");
  if (listBox) {
    listBox.innerHTML = getYupiterTasks().map(t => `
      <div class="planner-task-row ${t.done ? "done" : ""}" onclick="toggleYupiterTask('${t.id}')">
        <span style="font-size:18px;">${t.done ? "✅" : "⬜"}</span>
        <span style="font-size:13.5px;font-weight:700;flex:1;">${attrEsc(t.text)}</span>
      </div>`).join("");
  }
  const disp = document.getElementById("yupiterTimerDisp");
  if (disp) {
    const m = String(Math.floor(yupiterSec / 60)).padStart(2, "0");
    const s = String(yupiterSec % 60).padStart(2, "0");
    disp.textContent = `${m}:${s}`;
  }
}
function startYupiterTimer() {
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
}

/* ==================== MERKURIY — 16 TA KELAJAK KASBLARI & 1 DAQIQALIK ANIMATSION VIDEO ==================== */
const CAREERS_LIST = [
  { id: "astronaut", ico: "👨‍🚀", title: "Kosmonavt", sub: "Fazo va sayyoralar", bg: ["#0f172a", "#1d4ed8"], tools: "🚀 🛰️ 🪐", scenes: [
    "Kosmonavt — fazoga uchib, sayyoralar, yulduzlar va Oyni o‘rganadigan jasur kashfiyotchi!",
    "U kosmik stansiyada ilmiy tajribalar o‘tkazadi, Yer rasmlarini oladi va koinot sirlarini ochadi.",
    "Kosmonavt skafandr, raketa va eng zamonaviy kompyuterlardan foydalanadi.",
    "Kosmonavt bo‘lish uchun matematika, fizika, ingliz tilini yaxshi o‘qish va sport bilan shug‘ullanish kerak!"
  ]},
  { id: "dev", ico: "💻", title: "Dasturchi", sub: "Ilova va AI yaratuvchi", bg: ["#1e1b4b", "#4f46e5"], tools: "💻 ⚡ 📱", scenes: [
    "Dasturchi — siz ishlatayotgan telefon ilovalari, o‘yinlar va sun’iy intellektni yaratadigan mutaxassis!",
    "U kompyuter tilida kod yozib, insonlar hayotini osonlashtiradigan aqlli dasturlar tuzadi.",
    "Ishida noutbuk, algoritmlar, kod muharriri va bulutli serverlardan foydalanadi.",
    "Dasturchi bo‘lish uchun mantiq, matematika, ingliz tili va kompyuterda mashq qilish muhim!"
  ]},
  { id: "doctor", ico: "🩺", title: "Shifokor", sub: "Insonlar salomatligi", bg: ["#064e3b", "#059669"], tools: "🩺 ❤️ 💊", scenes: [
    "Shifokor — insonlarni davolab, sog‘lom va baxtli yashashiga yordam beradigan eng sharafli kasb!",
    "U bemorlarni ko‘rikdan o‘tkazadi, to‘g‘ri tashxis qo‘yadi va shifo beruvchi maslahatlar aytadi.",
    "Ishida stetoskop, mikroskop va zamonaviy tibbiy apparatlardan foydalanadi.",
    "Shifokor bo‘lish uchun biologiya, kimyo fanlarini sevish va mehribon bo‘lish kerak!"
  ]},
  { id: "robotics", ico: "🤖", title: "Robot Muhandisi", sub: "Aqlli robotlar yasash", bg: ["#1e293b", "#0284c7"], tools: "🤖 ⚙️ 🔋", scenes: [
    "Robot muhandisi — yuradigan, gapiradigan va odamlarga yordam beradigan aqlli robotlarni yaratadi!",
    "U robotning qo‘llari, datchiklari va miya dasturini loyihalab, sinovdan o‘tkazadi.",
    "Elektronika, 3D printer, mikrosxema va sun’iy intellekt texnologiyalaridan foydalanadi.",
    "Robototexnik bo‘lish uchun matematika, fizika va konstruktorlar bilan ishlashni o‘rgan!"
  ]},
  { id: "pilot", ico: "✈️", title: "Uchuvchi", sub: "Samolyot boshqaruvchi", bg: ["#0c4a6e", "#0ea5e9"], tools: "✈️ 🧭 🌍", scenes: [
    "Uchuvchi — ulkan samolyotlarni bulutlar orasidan olib o‘tib, odamlarni mamlakatlarga yetkazuvchi kasb!",
    "Har bir parvozdan oldin ob-havoni tekshiradi, yo‘nalish tuzadi va xavfsiz qo‘nishni ta’minlaydi.",
    "Samolyot kabinasidagi radar, kompas va boshqaruv shturvalidan foydalanadi.",
    "Uchuvchi bo‘lish uchun ko‘zlar o‘tkir, ingliz tili a’lo va geografiya bilimi kuchli bo‘lishi kerak!"
  ]},
  { id: "designer", ico: "🎨", title: "Dizayner / Rassom", sub: "Go‘zal olam yaratuvchi", bg: ["#831843", "#ec4899"], tools: "🎨 ✏️ ✨", scenes: [
    "Dizayner — multfilmlar, chiroyli ilovalar, kiyimlar va uylar ko‘rinishini o‘ylab topadigan ijodkor!",
    "U ranglarni uyg‘unlashtiradi, qahramonlar chizadi va dunyoni yanada chiroyli qiladi.",
    "Planshet, rangli qalamlar va grafik dizayn dasturlaridan foydalanadi.",
    "Dizayner bo‘lish uchun tasavvurni boyitish, rasm chizish va tabiat ranglarini kuzatish kerak!"
  ]},
  { id: "scientist", ico: "🔬", title: "Olim", sub: "Yangi kashfiyotlar", bg: ["#134e4a", "#14b8a6"], tools: "🔬 🧪 🔭", scenes: [
    "Olim — tabiat, koinot va materiya sirlarini tadqiq qilib, yangi kashfiyotlar qiladigan mutaxassis!",
    "U laboratoriyada tajribalar o‘tkazadi, kitoblar yozadi va insoniyatga yangi bilimlar ochadi.",
    "Mikroskop, teleskop, kolbalar va aniq o‘lchov asboblaridan foydalanadi.",
    "Olim bo‘lish uchun ko‘p savol berish, kitob o‘qish va kuzatuvchan bo‘lish kerak!"
  ]},
  { id: "architect", ico: "🏗️", title: "Me’mor (Arxitektor)", sub: "Zamonaviy binolar", bg: ["#78350f", "#d97706"], tools: "🏗️ 📐 🏛️", scenes: [
    "Me’mor — osmono‘par binolar, bog‘lar, ko‘priklar va maktablarning loyihasini chizadigan mutaxassis!",
    "U binolarning mustahkam, yorug‘ va chiroyli bo‘lishini oldindan rejalashtiradi.",
    "Chizmachilik asboblari, 3D modellashtirish dasturlari va geometriyadan foydalanadi.",
    "Me’mor bo‘lish uchun geometriya, chizmachilik va tasviriy san’atni yaxshi bilish zarur!"
  ]},
  { id: "teacher", ico: "👩‍🏫", title: "Ustoz / Mentor", sub: "Bilim ulashuvchi", bg: ["#7c2d12", "#ea580c"], tools: "📚 🎓 ✨", scenes: [
    "Ustoz — bolalarga o‘qish, yozish va hayotda to‘g‘ri yo‘l topishni o‘rgatadigan eng aziz inson!",
    "U darslarni qiziqarli o‘tadi, har bir o‘quvchining iste’dodini ochishga yordam beradi.",
    "Kitoblar, interaktiv doska va qiziqarli o‘yin usullaridan foydalanadi.",
    "Yaxshi ustoz bo‘lish uchun sabrli, bilimdon va bolalarni chin dildan sevuvchi bo‘lish kerak!"
  ]},
  { id: "eco", ico: "🌱", title: "Ekolog", sub: "Tabiat himoyachisi", bg: ["#14532d", "#22c55e"], tools: "🌱 🌍 💧", scenes: [
    "Ekolog — o‘rmonlar, daryolar, hayvonlar va toza havoni asrash uchun kurashadigan sayyora do‘sti!",
    "U daraxt ekadi, chiqindilarni qayta ishlashni yo‘lga qo‘yadi va tabiatni o‘rganadi.",
    "Suv va havo tahlil asboblari hamda quyosh energiyasidan foydalanadi.",
    "Ekolog bo‘lish uchun tabiatshunoslik, biologiya fanlarini sevish va atrof-muhitni asrash kerak!"
  ]},
  { id: "gamedev", ico: "🎮", title: "O‘yin Yaratuvchi", sub: "Ta’limiy o‘yinlar", bg: ["#4c1d95", "#8b5cf6"], tools: "🎮 🕹️ 🎨", scenes: [
    "O‘yin yaratuvchi — bolalar sevib o‘ynaydigan aqlli va qiziqarli o‘yin olamlarini yasaydigan ijodkor!",
    "U o‘yin qoidalari, qahramonlar harakati va qiziqarli topshiriqlarni o‘ylab topadi.",
    "Dasturlash tillari, 3D grafika va ovoz effektlaridan foydalanadi.",
    "Bu kasb uchun matematika, mantiq, tasavvur va dasturlashni o‘rganish kerak!"
  ]},
  { id: "aero", ico: "🚀", title: "Aviakosmik Muhandis", sub: "Raketa konstruktori", bg: ["#172554", "#3b82f6"], tools: "🚀 🛠️ 📡", scenes: [
    "Aviakosmik muhandis — raketalar, sun’iy yo‘ldoshlar va tezkor samolyotlarni loyihalab yasaydi!",
    "U uchish apparatlarining yengil, kuchli va xavfsiz bo‘lishini hisob-kitob qiladi.",
    "Aerodinamik quvurlar, kompyuter simulyatorlari va maxsus metallardan foydalanadi.",
    "Muhandis bo‘lish uchun fizika, matematika va chizmachilikda a’lochi bo‘lish kerak!"
  ]},
  { id: "director", ico: "🎥", title: "Kino & Multfilm Rejissyori", sub: "Multfilm yaratish", bg: ["#701a75", "#d946ef"], tools: "🎥 🎬 ⭐", scenes: [
    "Rejissyor — ajoyib multfilmlar va ibratli filmlarni sahnalashtirib tomoshabinga yetkazuvchi san’atkor!",
    "U aktyorlar va animatorlarga yo‘l ko‘rsatib, hayajonli hikoya yaratadi.",
    "Kamera, yorug‘lik chiroqlari va montaj dasturlaridan foydalanadi.",
    "Rejissyor bo‘lish uchun adabiyot, tarix va badiiy kitoblarni ko‘p o‘qish kerak!"
  ]},
  { id: "energy", ico: "⚡", title: "Energetik Muhandis", sub: "Quyosh & shamol kuchi", bg: ["#713f12", "#eab308"], tools: "⚡ ☀️ 🌬️", scenes: [
    "Energetik muhandis — quyosh nuri va shamoldan uylarimizga toza elektr energiyasi olib keluvchi mutaxassis!",
    "U quyosh panellari va elektr tarmoqlarining uzluksiz ishlashini ta’minlaydi.",
    "Quyosh batareyalari, generatorlar va aqlli hisoblagichlardan foydalanadi.",
    "Fizika va matematikani yaxshi o‘zlashtirsang, kelajakda ekologik energiya yaratasan!"
  ]},
  { id: "cyber", ico: "🔐", title: "Kiberxavfsizlik Mutaxassisi", sub: "Raqamli himoyachi", bg: ["#111827", "#06b6d4"], tools: "🔐 🛡️ 💻", scenes: [
    "Kiberxavfsizlik mutaxassisi — internetdagi kompyuterlar va ma’lumotlarni viruslardan himoya qiluvchi qahramon!",
    "U tizimlardagi xatolarni topadi va yomon xakerlardan mustahkam qalqon quradi.",
    "Shifrlash algoritmlari va maxsus xavfsizlik dasturlaridan foydalanadi.",
    "Kiber-himoyachi bo‘lish uchun mantiqiy fikrlash va dasturlashni chuqur o‘rganish kerak!"
  ]},
  { id: "vet", ico: "🦁", title: "Veterinar Shifokor", sub: "Hayvonlar do‘sti", bg: ["#3f6212", "#84cc16"], tools: "🐾 🩺 💚", scenes: [
    "Veterinar — kuchuklar, mushuklar, otlar va yovvoyi hayvonlarni davolaydigan mehribon shifokor!",
    "U jonivorlarning sog‘lig‘ini tekshiradi, ularga g‘amxo‘rlik qiladi va hayotini saqlab qoladi.",
    "Tibbiy asboblar va hayvonlarga mehr-e’tibor bilan yordam beradi.",
    "Veterinar bo‘lish uchun tabiat va hayvonlarni yaxshi ko‘rish hamda biologiya o‘qish kerak!"
  ]}
];

let careerVidRaf = null;
let careerVidPlaying = false;
let careerVidElapsed = 0;
let careerVidLastTs = 0;
let activeCareerObj = null;
const CAREER_VIDEO_DURATION = 60.0; // 1 minutlik video

function renderMerkuriyView() {
  renderMerkuriyCareers();
}

function renderMerkuriyCareers() {
  const grid = document.getElementById("careersGrid");
  if (!grid) return;
  const q = (document.getElementById("careerSearchInput")?.value || "").trim().toLowerCase();
  const filtered = q
    ? CAREERS_LIST.filter(c => c.title.toLowerCase().includes(q) || c.sub.toLowerCase().includes(q))
    : CAREERS_LIST;
  grid.innerHTML = filtered.map(c => `
    <button class="career-card-btn" onclick="openCareerVideo('${c.id}')">
      <div class="c-ico">${c.ico}</div>
      <div><b>${c.title}</b><span>${c.sub}</span></div>
    </button>`).join("");
}

function openCareerVideo(careerId) {
  const c = CAREERS_LIST.find(x => x.id === careerId);
  if (!c) return;
  activeCareerObj = c;
  careerVidElapsed = 0;
  careerVidPlaying = true;
  careerVidLastTs = performance.now();

  const box = document.getElementById("careerVideoPlayerBox");
  if (box) {
    box.style.display = "flex";
    document.getElementById("careerVideoTitle").textContent = `${c.ico} ${c.title} — 1 daqiqalik video`;
    box.scrollIntoView({ behavior: "smooth", block: "nearest" });
  }
  const btn = document.getElementById("careerPlayPauseBtn");
  if (btn) btn.textContent = "⏸ Pauza";

  // 1 minutlik hikoyani ovozda o'qib berish
  const fullNarration = `${c.title} kasbi haqida! ${c.scenes.join(" ")}`;
  if (typeof speakCustomText === "function") speakCustomText(fullNarration, null, "uz");

  cancelAnimationFrame(careerVidRaf);
  careerVidRaf = requestAnimationFrame(stepCareerVideoCanvas);
}

function toggleCareerVideoPlay() {
  if (careerVidElapsed >= CAREER_VIDEO_DURATION && activeCareerObj) {
    openCareerVideo(activeCareerObj.id);
    return;
  }
  careerVidPlaying = !careerVidPlaying;
  const btn = document.getElementById("careerPlayPauseBtn");
  if (btn) btn.textContent = careerVidPlaying ? "⏸ Pauza" : "▶️ Davom etish";
  if (careerVidPlaying) {
    careerVidLastTs = performance.now();
    careerVidRaf = requestAnimationFrame(stepCareerVideoCanvas);
  } else {
    if (typeof stopAllSpeech === "function") stopAllSpeech(false);
  }
}

function closeCareerVideo() {
  careerVidPlaying = false;
  cancelAnimationFrame(careerVidRaf);
  if (typeof stopAllSpeech === "function") stopAllSpeech(false);
  const box = document.getElementById("careerVideoPlayerBox");
  if (box) box.style.display = "none";
}

function stepCareerVideoCanvas(now) {
  if (!activeCareerObj) return;
  const dt = Math.min(0.1, (now - careerVidLastTs) / 1000);
  careerVidLastTs = now;
  if (careerVidPlaying) {
    careerVidElapsed = Math.min(CAREER_VIDEO_DURATION, careerVidElapsed + dt);
  }
  drawCareerFrame(activeCareerObj, careerVidElapsed);

  const pct = (careerVidElapsed / CAREER_VIDEO_DURATION) * 100;
  const progEl = document.getElementById("careerVideoProgress");
  if (progEl) progEl.style.width = `${pct}%`;
  const secInt = Math.floor(careerVidElapsed);
  const timeEl = document.getElementById("careerVideoTime");
  if (timeEl) timeEl.textContent = `00:${String(secInt).padStart(2, "0")} / 01:00`;

  const sceneIdx = Math.min(3, Math.floor(careerVidElapsed / 15));
  const subEl = document.getElementById("careerVideoSubtitle");
  if (subEl) subEl.textContent = activeCareerObj.scenes[sceneIdx];

  if (careerVidPlaying && careerVidElapsed < CAREER_VIDEO_DURATION) {
    careerVidRaf = requestAnimationFrame(stepCareerVideoCanvas);
  } else if (careerVidElapsed >= CAREER_VIDEO_DURATION) {
    careerVidPlaying = false;
    const btn = document.getElementById("careerPlayPauseBtn");
    if (btn) btn.textContent = "🔄 Qayta ko‘rish";
    addCoins(15, `${activeCareerObj.title} videosi ko‘rildi!`);
  }
}

function drawCareerFrame(c, t) {
  const canvas = document.getElementById("careerVideoCanvas");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");
  const W = canvas.width, H = canvas.height;
  const sceneIdx = Math.min(3, Math.floor(t / 15));
  const labels = ["1. Bu kim?", "2. Nima ishlar qiladi?", "3. Qanday vositalar ishlatadi?", "4. Qanday erishish mumkin?"];

  const grad = ctx.createLinearGradient(0, 0, W, H);
  grad.addColorStop(0, c.bg[0]);
  grad.addColorStop(1, c.bg[1]);
  ctx.fillStyle = grad;
  ctx.fillRect(0, 0, W, H);

  // Harakatlanuvchi yulduzlar
  for (let i = 0; i < 22; i++) {
    const sx = ((i * 67 + t * 18) % (W + 20)) - 10;
    const sy = ((i * 43) % (H - 40)) + 15;
    ctx.fillStyle = `rgba(255,255,255,${0.25 + 0.45 * Math.abs(Math.sin(t * 2 + i))})`;
    ctx.beginPath();
    ctx.arc(sx, sy, (i % 2) + 1.2, 0, Math.PI * 2);
    ctx.fill();
  }

  // Yuqori kadr sarlavhasi
  ctx.fillStyle = "rgba(255,255,255,0.16)";
  ctx.fillRect(16, 14, 235, 28);
  ctx.fillStyle = "#fde047";
  ctx.font = "bold 14px sans-serif";
  ctx.fillText(`${labels[sceneIdx]}`, 26, 33);

  // Markaziy harakatlanuvchi kasb qahramoni va vositalar
  const bob = Math.sin(t * 3.2) * 8;
  ctx.fillStyle = "rgba(255,255,255,0.12)";
  ctx.beginPath();
  ctx.arc(W / 2, 128 + bob, 54, 0, Math.PI * 2);
  ctx.fill();

  ctx.textAlign = "center";
  ctx.font = "64px sans-serif";
  const mainSymbol = sceneIdx === 2 ? (c.tools.split(" ")[1] || c.ico) : c.ico;
  ctx.fillText(mainSymbol, W / 2, 150 + bob);

  // Aylanuvchi vositalar
  const tools = c.tools.split(" ");
  tools.forEach((em, idx) => {
    const ang = t * 1.4 + idx * 2.1;
    const ox = W / 2 + Math.cos(ang) * 95;
    const oy = 126 + Math.sin(ang) * 32;
    ctx.font = "28px sans-serif";
    ctx.fillText(em, ox, oy);
  });

  // Pastki nom & sahna matni
  ctx.fillStyle = "rgba(0,0,0,0.45)";
  ctx.fillRect(0, H - 56, W, 56);
  ctx.fillStyle = "#ffffff";
  ctx.font = "bold 16px sans-serif";
  ctx.fillText(`${c.title} • ${c.sub}`, W / 2, H - 22);
  ctx.textAlign = "left";
}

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
