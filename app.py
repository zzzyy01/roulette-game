from flask import Flask, render_template_string, jsonify
import os
import json
import random
import requests

app = Flask(__name__)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")
MODEL_NAME = "gemini-2.5-flash"

FALLBACK_POOL = [
    "أرسل رسالة صوتية مدتها 10 ثوانٍ تغني فيها مقطعاً من أغنية عشوائية",
    "غيّر صورة حسابك الشخصية إلى صورة مضحكة يختارها الطرف الآخر لمدة ساعة",
    "اكتب اعترافاً صريحاً عن أول انطباع أخذته عن الطرف الآخر",
    "أرسل آخر صورة التقطتها في ألبوم الكاميرا بدون أي تعديل",
    "تحدث في الدردشة لمدة 5 دقائق باستخدام الإيموجي فقط بدون أي كلمة",
    "اكتب جملة مدح مبالغ فيها للطرف الآخر وكأنك تكتب قصيدة",
    "أجب بصراحة تامة: ما أكثر تصرف يزعجك ولا تبوح به عادةً؟",
    "أرسل رسالة صوتية وأنت تضحك ضحكة شريرة لمدة 5 ثوانٍ",
    "اكتب اسم الطرف الآخر في حالتك (Status) مع رمز تاج 👑 لمدة ساعتين",
    "اختر أغنية تهديها للطرف الآخر الآن واشرح سبب اختيارك",
    "اكتب 3 أشياء تحبها في شخصية الطرف الآخر بسرعة خلال 20 ثانية",
    "أرسل ملصقاً (Sticker) يعبّر عن حالتك النفسية الآن بدون شرح"
]

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>روليت العقابات العشوائية</title>
  <style>
    * { box-sizing: border-box; }
    body {
      font-family: Tahoma, Arial, sans-serif;
      background: radial-gradient(circle at top, #1e293b, #0f172a);
      color: #f8fafc;
      margin: 0;
      padding: 20px 15px;
      display: flex;
      flex-direction: column;
      align-items: center;
      min-height: 100vh;
    }
    h1 { color: #38bdf8; margin: 0 0 6px; font-size: 25px; }
    p.sub { color: #94a3b8; margin: 0 0 18px; font-size: 14px; }
    .wheel-box {
      position: relative;
      width: 85vw;
      height: 85vw;
      max-width: 330px;
      max-height: 330px;
      margin: 8px auto 22px;
    }
    .pointer {
      position: absolute;
      top: -14px;
      left: 50%;
      transform: translateX(-50%);
      width: 0; height: 0;
      border-left: 15px solid transparent;
      border-right: 15px solid transparent;
      border-top: 28px solid #f43f5e;
      filter: drop-shadow(0 3px 6px rgba(0,0,0,0.5));
      z-index: 10;
    }
    canvas {
      width: 100%;
      height: 100%;
      border-radius: 50%;
      border: 4px solid #334155;
      box-shadow: 0 0 30px rgba(56, 189, 248, 0.25);
    }
    .controls { display: flex; gap: 10px; flex-wrap: wrap; justify-content: center; }
    button {
      background: #0284c7;
      color: white;
      border: none;
      padding: 12px 20px;
      border-radius: 10px;
      font-size: 15px;
      font-weight: bold;
      cursor: pointer;
      transition: transform 0.15s, background 0.2s;
    }
    button:hover { background: #0369a1; }
    button:active { transform: scale(0.97); }
    button:disabled { opacity: 0.5; cursor: not-allowed; }
    button.secondary { background: #334155; }
    button.secondary:hover { background: #475569; }
    button.copy-btn { background: #10b981; margin-top: 10px; width: 100%; }
    button.copy-btn:hover { background: #059669; }

    .result-card {
      background: #1e293b;
      border: 1px solid #334155;
      border-radius: 14px;
      padding: 20px;
      margin-top: 20px;
      max-width: 370px;
      width: 100%;
      text-align: center;
      display: none;
      box-shadow: 0 10px 25px rgba(0,0,0,0.35);
    }
    .timer-badge {
      display: inline-block;
      background: rgba(244, 63, 94, 0.2);
      border: 1px solid #f43f5e;
      color: #fda4af;
      padding: 7px 16px;
      border-radius: 20px;
      font-weight: bold;
      font-size: 15px;
      margin-bottom: 12px;
    }
    .cards-grid {
      display: flex;
      gap: 15px;
      justify-content: center;
      margin-top: 18px;
    }
    .secret-card {
      background: linear-gradient(135deg, #6366f1, #ec4899);
      width: 150px;
      height: 190px;
      border-radius: 14px;
      display: flex;
      align-items: center;
      justify-content: center;
      font-size: 18px;
      font-weight: bold;
      cursor: pointer;
      padding: 14px;
      text-align: center;
      box-shadow: 0 8px 20px rgba(0,0,0,0.4);
      transition: transform 0.2s;
    }
    .secret-card:hover { transform: translateY(-4px); }
    .secret-card.revealed {
      background: #1e293b;
      border: 2px solid #10b981;
      font-size: 15px;
      line-height: 1.5;
      cursor: default;
    }
    .secret-card.burned {
      background: #0f172a;
      border: 1px dashed #475569;
      color: #64748b;
      font-size: 14px;
      cursor: default;
    }
    .toast {
      position: fixed;
      bottom: 20px;
      background: #10b981;
      color: #fff;
      padding: 10px 20px;
      border-radius: 10px;
      font-weight: bold;
      font-size: 14px;
      display: none;
      box-shadow: 0 5px 15px rgba(0,0,0,0.4);
      z-index: 100;
    }
  </style>
</head>
<body>

  <div id="toast" class="toast"></div>

  <div id="wheelView" style="text-align:center; width:100%; max-width:420px;">
    <h1>🎡 روليت العقابات</h1>
    <p class="sub">أدِر العجلة لتحصل على عقاب عشوائي للطرف الآخر</p>

    <div class="wheel-box">
      <div class="pointer"></div>
      <canvas id="wheelCanvas" width="400" height="400"></canvas>
    </div>

    <div class="controls">
      <button id="spinBtn" onclick="spinWheel()">أدِر العجلة 🎯</button>
      <button id="reloadBtn" class="secondary" onclick="loadWheel()">تغيير العقابات 🔄</button>
    </div>

    <div id="resultCard" class="result-card">
      <div id="directTimerBadge" class="timer-badge" style="display:none;">⏱️ وقت التنفيذ: 60 ثانية</div>
      <h3 id="resultTitle" style="margin:0 0 8px; color:#f43f5e;"></h3>
      <p id="resultText" style="font-size:17px; line-height:1.6; margin:0 0 12px;"></p>
      <button id="copyBtn" class="copy-btn" onclick="copyAction()">نسخ العقاب 📋</button>
    </div>
  </div>

  <div id="pickView" style="display:none; text-align:center; max-width:400px; width:100%;">
    <h1>🎴 اختر مصيرك بنفسك</h1>
    <p class="sub">اضغط على بطاقة واحدة فقط لكشف عقابك (البطاقة الأخرى ستحترق فوراً)</p>
    <div id="pickTimerBadge" class="timer-badge">⏳ اختر خلال: 15 ثانية</div>

    <div class="cards-grid">
      <div id="card1" class="secret-card" onclick="chooseCard(1)">بطاقة 1 ❓</div>
      <div id="card2" class="secret-card" onclick="chooseCard(2)">بطاقة 2 ❓</div>
    </div>

    <div id="pickResultBox" class="result-card" style="display:none; margin: 20px auto 0;">
      <p id="chosenPunishmentText" style="font-size:16px; line-height:1.6; margin-top:0;"></p>
      <button class="copy-btn" onclick="copyChosen()">نسخ العقاب 📋</button>
      <button class="secondary" style="margin-top:10px; width:100%;" onclick="window.location.href='/'">الانتقال للعجلة لأعاقبه بدوري 🎡</button>
    </div>
  </div>

  <script>
    const colors = ["#e11d48", "#7c3aed", "#0284c7", "#059669", "#d97706", "#db2777", "#4f46e5", "#0d9488"];
    let segments = [];
    let currentAngle = 0;
    let isSpinning = false;
    let textToCopy = "";
    let chosenPunishmentRaw = "";
    let pickPayload = null;
    let countdownInterval = null;
    let audioCtx = null;

    function initAudio() {
      if (!audioCtx) {
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        if (AudioContext) audioCtx = new AudioContext();
      }
      if (audioCtx && audioCtx.state === "suspended") {
        audioCtx.resume();
      }
    }

    function playTick() {
      try {
        initAudio();
        if (!audioCtx) return;
        const osc = audioCtx.createOscillator();
        const gain = audioCtx.createGain();
        osc.type = "triangle";
        osc.frequency.setValueAtTime(700, audioCtx.currentTime);
        osc.frequency.exponentialRampToValueAtTime(200, audioCtx.currentTime + 0.045);
        gain.gain.setValueAtTime(0.28, audioCtx.currentTime);
        gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + 0.045);
        osc.connect(gain);
        gain.connect(audioCtx.destination);
        osc.start();
        osc.stop(audioCtx.currentTime + 0.045);
      } catch (e) {}
    }

    function playWinSound() {
      try {
        initAudio();
        if (!audioCtx) return;
        const notes = [523.25, 659.25, 783.99];
        notes.forEach((freq, idx) => {
          const osc = audioCtx.createOscillator();
          const gain = audioCtx.createGain();
          osc.type = "sine";
          osc.frequency.setValueAtTime(freq, audioCtx.currentTime + idx * 0.09);
          gain.gain.setValueAtTime(0.25, audioCtx.currentTime + idx * 0.09);
          gain.gain.exponentialRampToValueAtTime(0.001, audioCtx.currentTime + idx * 0.09 + 0.25);
          osc.connect(gain);
          gain.connect(audioCtx.destination);
          osc.start(audioCtx.currentTime + idx * 0.09);
          osc.stop(audioCtx.currentTime + idx * 0.09 + 0.25);
        });
      } catch (e) {}
    }

    function showToast(msg) {
      const t = document.getElementById("toast");
      t.innerText = msg;
      t.style.display = "block";
      setTimeout(() => { t.style.display = "none"; }, 2500);
    }

    function encodeData(obj) {
      const bytes = new TextEncoder().encode(JSON.stringify(obj));
      let bin = "";
      bytes.forEach(b => bin += String.fromCharCode(b));
      return btoa(bin);
    }

    function decodeData(str) {
      const bin = atob(str);
      const bytes = Uint8Array.from(bin, c => c.charCodeAt(0));
      return JSON.parse(new TextDecoder().decode(bytes));
    }

    const params = new URLSearchParams(window.location.search);
    if (params.has("pick")) {
      try {
        pickPayload = decodeData(params.get("pick"));
        document.getElementById("wheelView").style.display = "none";
        document.getElementById("pickView").style.display = "block";
        const savedChoice = localStorage.getItem("picked_" + pickPayload.id);
        if (savedChoice) {
          document.getElementById("pickTimerBadge").style.display = "none";
          revealCardUI(parseInt(savedChoice), false);
        } else {
          startPickCountdown();
        }
      } catch (e) {
        alert("رابط الاختيار غير صالح!");
      }
    } else {
      loadWheel();
    }

    function startPickCountdown() {
      let timeLeft = 15;
      const badge = document.getElementById("pickTimerBadge");
      countdownInterval = setInterval(() => {
        timeLeft--;
        badge.innerText = `⏳ اختر خلال: ${timeLeft} ثانية`;
        if (timeLeft <= 0) {
          clearInterval(countdownInterval);
          const autoChoice = Math.random() < 0.5 ? 1 : 2;
          chooseCard(autoChoice);
        }
      }, 1000);
    }

    function startDirectCountdown() {
      clearInterval(countdownInterval);
      let timeLeft = 60;
      const badge = document.getElementById("directTimerBadge");
      badge.style.display = "inline-block";
      badge.innerText = `⏱️ وقت التنفيذ: ${timeLeft} ثانية`;
      countdownInterval = setInterval(() => {
        timeLeft--;
        if (timeLeft > 0) {
          badge.innerText = `⏱️ وقت التنفيذ: ${timeLeft} ثانية`;
        } else {
          clearInterval(countdownInterval);
          badge.innerText = "⏰ انتهى الوقت!";
        }
      }, 1000);
    }

    async function loadWheel() {
      if (isSpinning) return;
      clearInterval(countdownInterval);
      document.getElementById("resultCard").style.display = "none";
      const reloadBtn = document.getElementById("reloadBtn");
      reloadBtn.disabled = true;
      reloadBtn.innerText = "جاري التوليد... ⏳";
      try {
        const res = await fetch("/api/wheel");
        const data = await res.json();
        segments = data.segments;
        drawWheel();
      } finally {
        reloadBtn.disabled = false;
        reloadBtn.innerText = "تغيير العقابات 🔄";
      }
    }

    function drawWheel() {
      const canvas = document.getElementById("wheelCanvas");
      const ctx = canvas.getContext("2d");
      const num = segments.length;
      if (num === 0) return;
      const arc = (2 * Math.PI) / num;
      ctx.clearRect(0, 0, 400, 400);

      for (let i = 0; i < num; i++) {
        const angle = currentAngle + i * arc - Math.PI / 2;
        ctx.beginPath();
        ctx.fillStyle = colors[i % colors.length];
        ctx.moveTo(200, 200);
        ctx.arc(200, 200, 196, angle, angle + arc);
        ctx.fill();
        ctx.lineWidth = 2;
        ctx.strokeStyle = "#0f172a";
        ctx.stroke();

        ctx.save();
        ctx.translate(200, 200);
        ctx.rotate(angle + arc / 2);
        ctx.textAlign = "right";
        ctx.fillStyle = "#fff";
        ctx.font = "bold 17px Tahoma";
        ctx.fillText(segments[i].label, 175, 6);
        ctx.restore();
      }

      ctx.beginPath();
      ctx.arc(200, 200, 22, 0, 2 * Math.PI);
      ctx.fillStyle = "#0f172a";
      ctx.fill();
      ctx.lineWidth = 3;
      ctx.strokeStyle = "#38bdf8";
      ctx.stroke();
    }

    function getCurrentSegmentIndex() {
      const num = segments.length;
      const arc = (2 * Math.PI) / num;
      const normalized = (((-currentAngle) % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI);
      return Math.floor(normalized / arc) % num;
    }

    function spinWheel() {
      if (isSpinning || segments.length === 0) return;
      initAudio();
      isSpinning = true;
      clearInterval(countdownInterval);
      document.getElementById("resultCard").style.display = "none";
      document.getElementById("spinBtn").disabled = true;

      const startAngle = currentAngle;
      const totalRotation = (6 + Math.random() * 4) * 2 * Math.PI;
      const duration = 4200;
      const startTime = performance.now();
      let lastIndex = getCurrentSegmentIndex();

      function animate(now) {
        const elapsed = now - startTime;
        const progress = Math.min(elapsed / duration, 1);
        const easeOut = 1 - Math.pow(1 - progress, 4);
        currentAngle = startAngle + totalRotation * easeOut;
        drawWheel();

        const currentIndex = getCurrentSegmentIndex();
        if (currentIndex !== lastIndex) {
          playTick();
          lastIndex = currentIndex;
        }

        if (progress < 1) {
          requestAnimationFrame(animate);
        } else {
          isSpinning = false;
          document.getElementById("spinBtn").disabled = false;
          playWinSound();
          showResult(segments[getCurrentSegmentIndex()]);
        }
      }

      requestAnimationFrame(animate);
    }

    function showResult(item) {
      const card = document.getElementById("resultCard");
      const title = document.getElementById("resultTitle");
      const text = document.getElementById("resultText");
      const copyBtn = document.getElementById("copyBtn");
      const timerBadge = document.getElementById("directTimerBadge");

      card.style.display = "block";

      if (item.type === "direct") {
        title.innerText = "🎯 العقاب الذي ظهر:";
        text.innerText = item.text;
        textToCopy = item.text;
        copyBtn.innerText = "نسخ العقاب 📋";
        startDirectCountdown();
      } else {
        timerBadge.style.display = "none";
        const id = Date.now().toString(36);
        const code = encodeData({ id, opt1: item.opt1, opt2: item.opt2 });
        const link = `${window.location.origin}/?pick=${encodeURIComponent(code)}`;
        title.innerText = "🎴 وقعت في ورطة مزدوجة!";
        text.innerText = "أرسل الرابط السري للطرف الآخر ليختار بنفسه بين بطاقتين مغلقتين:";
        textToCopy = link;
        copyBtn.innerText = "نسخ الرابط 🔗";
      }
    }

    function copyAction() {
      if (!textToCopy) return;
      navigator.clipboard.writeText(textToCopy);
      showToast("✅ تم النسخ!");
    }

    function chooseCard(num) {
      if (!pickPayload) return;
      const key = "picked_" + pickPayload.id;
      if (localStorage.getItem(key)) return;
      clearInterval(countdownInterval);
      document.getElementById("pickTimerBadge").style.display = "none";
      localStorage.setItem(key, num);
      revealCardUI(num, true);
    }

    function revealCardUI(num, withSound) {
      if (withSound) playWinSound();
      const c1 = document.getElementById("card1");
      const c2 = document.getElementById("card2");
      const chosenText = num === 1 ? pickPayload.opt1 : pickPayload.opt2;
      chosenPunishmentRaw = chosenText;

      if (num === 1) {
        c1.className = "secret-card revealed";
        c1.innerText = chosenText;
        c2.className = "secret-card burned";
        c2.innerText = "احترق هذا الخيار 🔥";
      } else {
        c2.className = "secret-card revealed";
        c2.innerText = chosenText;
        c1.className = "secret-card burned";
        c1.innerText = "احترق هذا الخيار 🔥";
      }

      document.getElementById("pickResultBox").style.display = "block";
      document.getElementById("chosenPunishmentText").innerText = "عقابك المختار: " + chosenText;
    }

    function copyChosen() {
      if (!chosenPunishmentRaw) return;
      navigator.clipboard.writeText(chosenPunishmentRaw);
      showToast("✅ تم نسخ العقاب!");
    }
  </script>
</body>
</html>"""

def generate_ai_punishments():
    if not GEMINI_API_KEY or GEMINI_API_KEY == "ضع_مفتاح_AQ_هنا":
        return []

    prompt = (
        "أنت مصمم لعبة روليت تحديات وعقابات مسلية بين شخصين (أصدقاء أو أحباب) يتحدثان عبر الدردشة. "
        "اكتب 10 تحديات أو عقابات أو أسئلة صراحة عشوائية، متنوعة، قصيرة (لا يتجاوز الواحد 15 كلمة)، "
        "مناسبة للتنفيذ عبر الهاتف أو الدردشة (مثل إرسال صوتية، تغيير صورة، اعتراف طريف، تحدي كتابة، سؤال جريء لطيف). "
        "تجنب التكرار والكليشيهات، واجعلها باللغة العربية السلسة. "
        "أعد النتيجة بصيغة JSON Array فقط هكذا: [\"تحدي 1\", \"تحدي 2\"] بدون أي نص إضافي."
    )

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{MODEL_NAME}:generateContent"
    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": GEMINI_API_KEY.strip()
    }
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": 1.1}
    }

    try:
        res = requests.post(url, headers=headers, json=payload, timeout=8)
        if res.status_code == 200:
            raw_text = res.json()["candidates"][0]["content"]["parts"][0]["text"].strip()
            if raw_text.startswith("```"):
                raw_text = raw_text.split("\n", 1)[1].rsplit("```", 1)[0].strip()
            items = json.loads(raw_text)
            if isinstance(items, list) and len(items) > 0:
                print("✅ تم توليد عقابات جديدة بالذكاء الاصطناعي بنجاح!")
                return [str(x).strip() for x in items if len(str(x).strip()) > 5]
    except Exception as e:
        print("⚠️ تعذر الاتصال بالذكاء الاصطناعي:", e)
    return []

def fetch_reddit_punishments():
    subreddits = ["TruthOrDare", "WouldYouRather", "AskReddit"]
    sorts = ["hot", "top?t=month", "new"]
    chosen_sub = random.choice(subreddits)
    chosen_sort = random.choice(sorts)

    fetched = []
    try:
        headers = {"User-Agent": "RouletteChallengeApp/2.0"}
        url = f"https://www.reddit.com/r/{chosen_sub}/{chosen_sort}.json?limit=25"
        res = requests.get(url, headers=headers, timeout=4)
        if res.status_code == 200:
            posts = res.json().get("data", {}).get("children", [])
            titles = [
                p["data"]["title"] for p in posts
                if not p["data"].get("stickied")
                and not p["data"].get("over_18")
                and 15 < len(p["data"]["title"]) < 90
            ]
            random.shuffle(titles)
            for title in titles[:3]:
                tr = requests.get(
                    "https://api.mymemory.translated.net/get",
                    params={"q": title, "langpair": "en|ar"},
                    timeout=3
                )
                if tr.status_code == 200:
                    ar_text = tr.json().get("responseData", {}).get("translatedText", "")
                    if ar_text and "MYMEMORY" not in ar_text.upper():
                        fetched.append(ar_text)
    except Exception:
        pass
    return fetched

@app.route("/")
def index():
    return render_template_string(HTML_PAGE)

@app.route("/api/wheel")
def get_wheel_data():
    pool = []
    pool.extend(generate_ai_punishments())
    if len(pool) < 10:
        pool.extend(fetch_reddit_punishments())
    if len(pool) < 10:
        backup = FALLBACK_POOL.copy()
        random.shuffle(backup)
        pool.extend(backup)

    random.shuffle(pool)

    segments = []
    for i in range(6):
        segments.append({
            "type": "direct",
            "label": f"عقاب #{i+1}",
            "text": pool[i]
        })

    segments.append({
        "type": "choice",
        "label": "اختر بين 2 🎴",
        "opt1": pool[6],
        "opt2": pool[7]
    })
    segments.append({
        "type": "choice",
        "label": "ورطة مزدوجة 🎴",
        "opt1": pool[8],
        "opt2": pool[9]
    })

    random.shuffle(segments)
    return jsonify({"segments": segments})

if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5050))
    app.run(host="0.0.0.0", port=port, debug=False)
