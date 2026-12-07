# -*- coding: utf-8 -*-
import os
import re
import json
import time
import html
import random
import threading
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed, wait, FIRST_COMPLETED
from concurrent.futures import TimeoutError as FuturesTimeout
from flask import Flask, render_template_string, jsonify, request

app = Flask(__name__)

GEMINI_API_KEY = os.environ.get("GEMINI_API_KEY", "")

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
    "أرسل ملصقاً (Sticker) يعبّر عن حالتك النفسية الآن بدون شرح",
    "سجّل رسالة صوتية تقلّد فيها مذيع أخبار يعلن خبراً عاجلاً عن الطرف الآخر",
    "أرسل لقطة شاشة (Screenshot) لأكثر 3 تطبيقات استخدمتها اليوم",
    "اكتب رسالة اعتذار رسمية وكأنك في محكمة عن شيء بسيط فعلته مؤخراً",
    "أرسل صورة لأقرب شيء بجانبك الآن واشرح قصته في سطر واحد",
    "تحدث بلهجة مختلفة تماماً في 3 رسائل صوتية متتالية",
    "اختر لقباً جديداً لنفسك يختاره الطرف الآخر والتزم به طوال اليوم",
    "أجب بـ (نعم) أو (لا) فقط على 3 أسئلة سريعة يطرحها الطرف الآخر",
    "أرسل أول كلمة تخطر ببالك عند سماع اسم الطرف الآخر بدون تفكير",
    "اكتب قصة خيالية من 3 أسطر يكون بطلها أنت والطرف الآخر",
    "أرسل رسالة صوتية وأنت تحاول إقناع الطرف الآخر بشراء قلم حبر عادي",
    "كشف السجل: اذكر آخر شيء بحثت عنه في يوتيوب أو جوجل اليوم",
    "امنح الطرف الآخر أمنية واحدة بسيطة تُنفّذ فوراً في الدردشة",
    "اكتب رسالة كاملة بدون استخدام حرف الألف (ا) نهائياً",
    "أرسل رسالة صوتية همساً كأنك تخبر سراً خطيراً للغاية",
    "اعترف بشيء طفولي ما زلت تفعله حتى اليوم ولا يعرفه أحد",
    "أرسل إيموجي واحد فقط يلخص علاقتك بالطرف الآخر واشرح السبب",
    "اكتب 5 كلمات تصف بها الطرف الآخر بشرط أن تبدأ جميعها بنفس الحرف",
    "سجّل رسالة صوتية وأنت تحاول عدم الضحك لمدة 10 ثوانٍ",
    "ما أكثر موقف محرج تتذكره كلما حاولت النوم؟ احكِه باختصار",
    "أرسل صورة لشاشة القفل في هاتفك الآن",
    "اكتب اعتذاراً درامياً مبالغاً فيه لأنك تأخرت في الرد ثانية واحدة",
    "لو كان بإمكانك حذف صفة واحدة من شخصيتك أو استبدالها، ماذا تختار؟",
    "أرسل أغرب صورة محفوظة في مجلد التنزيلات أو المحفوظات لديك",
    "تحدث بصيغة المتكلم الملكي (نحن ونأمر) في رسائلك الخمس القادمة",
    "ما الشيء الذي تندم أنك لم تقله في وقته لشخص ما؟",
    "أرسل رسالة صوتية تقلد فيها صوت شخصية كرتونية مشهورة",
    "اختر فيلماً أو مسلسلاً يصف حياة الطرف الآخر من وجهة نظرك",
    "اكتب وعداً صغيراً ستنفذه للطرف الآخر خلال هذا الأسبوع",
    "أرسل رسالة صوتية تشرح فيها كيف تعرفت على الطرف الآخر وكأنك تروي فيلماً",
    "ضع إيموجي يختاره الطرف الآخر بجانب اسمك لمدة 3 ساعات",
    "ما أغرب حلم رأيته مؤخراً وما زلت تتذكر تفاصيله؟",
    "أرسل صورة لكوب قهوتك أو شايك أو مشروبك الحالي",
    "اكتب جملة مشفّرة يفهمها الطرف الآخر فقط بدون شرح للبقية",
    "قيّم مزاجك اليوم من 10 مع ذكر السبب الحقيقي في سطر واحد",
    "أرسل رسالة صوتية وأنت تتثاءب وتدّعي أنك استيقظت للتو",
    "ما أكثر عادة غريبة لاحظتها في الطرف الآخر وتضحكك؟",
    "اكتب 3 أمنيات تتمنى تحقيقها قبل نهاية العام الحالي",
    "اختر تحدياً بسيطاً من عندك وأرسله للطرف الآخر لينفذه بدلاً عنك"
]

CREATIVE_CATEGORIES = [
    "تحديات رسائل صوتية وتمثيل وتقليد أصوات أو لهجات",
    "أسئلة صراحة نفسية عميقة وغير متوقعة تكشف جانب خفي من الشخصية",
    "مقالب دردشة خفيفة وتغيير حالة الحساب أو الصورة الشخصية مؤقتاً",
    "تحديات سرعة وارتجال خلال 15 ثانية فقط",
    "كشف أسرار الهاتف البسيطة مثل آخر صورة أو آخر بحث أو أكثر تطبيق استخداماً",
    "تحديات كتابة إبداعية طريفة أو مدح مبالغ فيه أو تأليف قصة قصيرة",
    "قيود تواصل مؤقتة مثل الكتابة بالإيموجي فقط أو بدون حرف معين",
    "تنازلات ودلال وطلبات طريفة يختارها الطرف الآخر",
    "مواقف تخيلية طريفة وسيناريوهات ماذا لو بين شخصين",
    "تحديات ذكاء وملاحظة سريعة حول تفاصيل المحادثات السابقة"
]

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>روليت العقابات العشوائية</title>
  <style>
    * { box-sizing: border-box; -webkit-tap-highlight-color: transparent; }
    body {
      font-family: 'Segoe UI', Tahoma, 'Noto Sans Arabic', -apple-system, BlinkMacSystemFont, sans-serif;
      background: radial-gradient(circle at top, #1e293b, #0f172a);
      color: #f8fafc;
      margin: 0;
      padding: 18px 14px 36px;
      display: flex;
      flex-direction: column;
      align-items: center;
      min-height: 100vh;
    }
    .top-bar {
      width: 100%;
      max-width: 420px;
      display: flex;
      justify-content: flex-end;
      margin-bottom: 4px;
    }
    .sound-btn {
      background: rgba(51, 65, 85, 0.7);
      border: 1px solid #475569;
      color: #e2e8f0;
      padding: 6px 12px;
      border-radius: 20px;
      font-size: 12px;
      font-weight: bold;
      cursor: pointer;
    }
    h1 { color: #38bdf8; margin: 0 0 6px; font-size: 25px; }
    p.sub { color: #94a3b8; margin: 0 0 8px; font-size: 14px; }
    .source-pill {
      display: inline-block;
      font-size: 12px;
      padding: 5px 13px;
      border-radius: 14px;
      margin-bottom: 14px;
      background: rgba(56, 189, 248, 0.12);
      border: 1px solid rgba(56, 189, 248, 0.35);
      color: #7dd3fc;
    }
    .source-pill.warn {
      background: rgba(245, 158, 11, 0.12);
      border-color: rgba(245, 158, 11, 0.4);
      color: #fcd34d;
    }
    .wheel-box {
      position: relative;
      width: 84vw;
      height: 84vw;
      max-width: 330px;
      max-height: 330px;
      margin: 6px auto 22px;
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
      display: block;
    }
    .controls { display: flex; gap: 10px; flex-wrap: wrap; justify-content: center; }
    button.main-btn {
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
    button.main-btn:hover { background: #0369a1; }
    button.main-btn:active { transform: scale(0.97); }
    button.main-btn:disabled { opacity: 0.5; cursor: not-allowed; }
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
    .manual-copy-box {
      width: 100%;
      margin-top: 10px;
      padding: 9px;
      border-radius: 8px;
      border: 1px solid #475569;
      background: #0f172a;
      color: #f8fafc;
      font-size: 13px;
      text-align: center;
      display: none;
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

  <div class="top-bar">
    <button id="soundToggleBtn" class="sound-btn" onclick="toggleSound()">🔊 الصوت مفعل</button>
  </div>

  <div id="wheelView" style="text-align:center; width:100%; max-width:420px;">
    <h1>🎡 روليت العقابات</h1>
    <p class="sub">أدِر العجلة لتحصل على عقاب عشوائي للطرف الآخر</p>
    <div id="sourceBadge" class="source-pill">جاري تجهيز العقابات...</div>

    <div class="wheel-box">
      <div class="pointer"></div>
      <canvas id="wheelCanvas"></canvas>
    </div>

    <div class="controls">
      <button id="spinBtn" class="main-btn" onclick="spinWheel()">أدِر العجلة 🎯</button>
      <button id="reloadBtn" class="main-btn secondary" onclick="loadWheel()">تغيير العقابات 🔄</button>
    </div>

    <div id="resultCard" class="result-card">
      <div id="directTimerBadge" class="timer-badge" style="display:none;">⏱️ وقت التنفيذ: 60 ثانية</div>
      <h3 id="resultTitle" style="margin:0 0 8px; color:#f43f5e;"></h3>
      <p id="resultText" style="font-size:17px; line-height:1.6; margin:0 0 12px;"></p>
      <button id="copyBtn" class="main-btn copy-btn" onclick="copyAction()">نسخ العقاب 📋</button>
      <input id="manualCopyWheel" class="manual-copy-box" type="text" readonly onclick="this.select()" />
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
      <button class="main-btn copy-btn" onclick="copyChosen()">نسخ العقاب 📋</button>
      <input id="manualCopyPick" class="manual-copy-box" type="text" readonly onclick="this.select()" />
      <button class="main-btn secondary" style="margin-top:10px; width:100%;" onclick="window.location.href='/'">الانتقال للعجلة لأعاقبه بدوري 🎡</button>
    </div>
  </div>

  <div id="errorView" class="result-card" style="display:none; margin-top:40px;">
    <h3 style="color:#f43f5e; margin-top:0;">⚠️ رابط البطاقة غير مكتمل</h3>
    <p style="color:#cbd5e1; font-size:15px; line-height:1.6;">يبدو أن الرابط انقطع أثناء النسخ في الدردشة. اطلب من الطرف الآخر إعادة إرساله أو افتح العجلة الرئيسية.</p>
    <button class="main-btn" style="width:100%;" onclick="window.location.href='/'">فتح عجلة الروليت 🎡</button>
  </div>

  <script>
    const BACKUP_CLIENT_POOL = [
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
      "سجّل رسالة صوتية تقلّد فيها مذيع أخبار يعلن خبراً عاجلاً عن الطرف الآخر",
      "أرسل لقطة شاشة (Screenshot) لأكثر 3 تطبيقات استخدمتها اليوم",
      "اكتب رسالة اعتذار رسمية وكأنك في محكمة عن شيء بسيط فعلته مؤخراً",
      "أرسل صورة لأقرب شيء بجانبك الآن واشرح قصته في سطر واحد",
      "تحدث بلهجة مختلفة تماماً في 3 رسائل صوتية متتالية",
      "اختر لقباً جديداً لنفسك يختاره الطرف الآخر والتزم به طوال اليوم",
      "أجب بـ (نعم) أو (لا) فقط على 3 أسئلة سريعة يطرحها الطرف الآخر",
      "أرسل أول كلمة تخطر ببالك عند سماع اسم الطرف الآخر بدون تفكير",
      "اكتب قصة خيالية من 3 أسطر يكون بطلها أنت والطرف الآخر",
      "كشف السجل: اذكر آخر شيء بحثت عنه في يوتيوب أو جوجل اليوم"
    ];

    const colors = ["#e11d48", "#7c3aed", "#0284c7", "#059669", "#d97706", "#db2777", "#4f46e5", "#0d9488"];
    let segments = [];
    let currentAngle = 0;
    let isSpinning = false;
    let textToCopy = "";
    let chosenPunishmentRaw = "";
    let pickPayload = null;
    let countdownInterval = null;
    let audioCtx = null;
    let soundEnabled = true;
    const memoryStore = {};

    function safeGet(key, fallback) {
      try {
        const val = localStorage.getItem(key);
        return val !== null ? val : (memoryStore[key] || fallback);
      } catch (e) {
        return memoryStore[key] || fallback;
      }
    }

    function safeSet(key, val) {
      memoryStore[key] = val;
      try {
        localStorage.setItem(key, val);
      } catch (e) {}
    }

    function toggleSound() {
      soundEnabled = !soundEnabled;
      document.getElementById("soundToggleBtn").innerText = soundEnabled ? "🔊 الصوت مفعل" : "🔇 مكتوم";
    }

    function getHistory() {
      try {
        return JSON.parse(safeGet("roulette_seen_v8", "[]"));
      } catch (e) {
        return [];
      }
    }

    function saveToHistory(newSegments) {
      try {
        let hist = getHistory();
        newSegments.forEach(s => {
          if (s.text) hist.push(s.text);
          if (s.opt1) hist.push(s.opt1);
          if (s.opt2) hist.push(s.opt2);
        });
        hist = Array.from(new Set(hist)).slice(-60);
        safeSet("roulette_seen_v8", JSON.stringify(hist));
      } catch (e) {}
    }

    function getAiBuffer() {
      try {
        return JSON.parse(safeGet("roulette_ai_buffer_v8", "[]"));
      } catch (e) {
        return [];
      }
    }

    function setAiBuffer(list) {
      safeSet("roulette_ai_buffer_v8", JSON.stringify(list));
    }

    function buildSegmentsFromPool(pool) {
      const cleanPool = Array.from(new Set((pool || []).filter(x => typeof x === "string" && x.trim().length > 4)));
      const backupShuffled = [...BACKUP_CLIENT_POOL].sort(() => Math.random() - 0.5);
      for (const item of backupShuffled) {
        if (cleanPool.length >= 10) break;
        if (!cleanPool.includes(item)) cleanPool.push(item);
      }
      const shuffled = cleanPool.slice(0, 10).sort(() => Math.random() - 0.5);
      const built = [];
      for (let i = 0; i < 6; i++) {
        built.push({ type: "direct", label: `عقاب #${i + 1}`, text: shuffled[i] });
      }
      built.push({ type: "choice", label: "اختر بين 2 🎴", opt1: shuffled[6], opt2: shuffled[7] });
      built.push({ type: "choice", label: "ورطة مزدوجة 🎴", opt1: shuffled[8], opt2: shuffled[9] });
      return built.sort(() => Math.random() - 0.5);
    }

    function initAudio() {
      if (!soundEnabled) return;
      if (!audioCtx) {
        const AudioContext = window.AudioContext || window.webkitAudioContext;
        if (AudioContext) audioCtx = new AudioContext();
      }
      if (audioCtx && audioCtx.state === "suspended") {
        audioCtx.resume();
      }
    }

    function playTick() {
      if (!soundEnabled) return;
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
      if (!soundEnabled) return;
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

    async function copyTextSafe(text, toastMsg, fallbackInputId) {
      if (!text) return;
      try {
        if (navigator.clipboard && navigator.clipboard.writeText) {
          await navigator.clipboard.writeText(text);
          showToast(toastMsg);
          return;
        }
      } catch (e) {}

      try {
        const ta = document.createElement("textarea");
        ta.value = text;
        ta.style.position = "fixed";
        ta.style.opacity = "0";
        document.body.appendChild(ta);
        ta.focus();
        ta.select();
        const ok = document.execCommand("copy");
        document.body.removeChild(ta);
        if (ok) {
          showToast(toastMsg);
          return;
        }
      } catch (e) {}

      const box = document.getElementById(fallbackInputId);
      if (box) {
        box.value = text;
        box.style.display = "block";
        box.focus();
        box.select();
        showToast("اضغط مطولاً على المربع بالأسفل للنسخ");
      }
    }

    function encodeData(obj) {
      const bytes = new TextEncoder().encode(JSON.stringify(obj));
      let bin = "";
      bytes.forEach(b => bin += String.fromCharCode(b));
      return btoa(bin).replace(/\+/g, "-").replace(/\//g, "_").replace(/=+$/, "");
    }

    function decodeData(str) {
      let b64 = (str || "").trim().replace(/-/g, "+").replace(/_/g, "/");
      while (b64.length % 4 !== 0) b64 += "=";
      const bin = atob(b64);
      const bytes = Uint8Array.from(bin, c => c.charCodeAt(0));
      return JSON.parse(new TextDecoder().decode(bytes));
    }

    async function fetchRedditClient() {
      const subs = ["TruthOrDare", "WouldYouRather", "AskReddit", "couplememes"];
      const sub = subs[Math.floor(Math.random() * subs.length)];
      const ctrl = new AbortController();
      const timer = setTimeout(() => ctrl.abort(), 1200);
      try {
        const res = await fetch(`https://www.reddit.com/r/${sub}/hot.json?limit=25`, { signal: ctrl.signal });
        clearTimeout(timer);
        if (!res.ok) return [];
        const json = await res.json();
        const posts = (json.data && json.data.children) || [];
        const titles = posts
          .map(p => (p.data && p.data.title ? p.data.title.trim() : ""))
          .filter((t, idx) => {
            const d = posts[idx].data;
            return d && !d.stickied && !d.over_18 && t.length > 15 && t.length < 110;
          });
        return titles.sort(() => Math.random() - 0.5).slice(0, 6);
      } catch (e) {
        clearTimeout(timer);
        return [];
      }
    }

    const params = new URLSearchParams(window.location.search);
    if (params.has("pick")) {
      try {
        pickPayload = decodeData(params.get("pick"));
        if (!pickPayload || !pickPayload.opt1 || !pickPayload.opt2) throw new Error("Invalid payload");
        document.getElementById("wheelView").style.display = "none";
        document.getElementById("pickView").style.display = "block";
        const savedChoice = safeGet("picked_" + pickPayload.id, null);
        if (savedChoice) {
          document.getElementById("pickTimerBadge").style.display = "none";
          revealCardUI(parseInt(savedChoice, 10), false);
        } else {
          startPickCountdown();
        }
      } catch (e) {
        document.getElementById("wheelView").style.display = "none";
        document.getElementById("errorView").style.display = "block";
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
      document.getElementById("manualCopyWheel").style.display = "none";
      const reloadBtn = document.getElementById("reloadBtn");
      const badge = document.getElementById("sourceBadge");

      const hist = getHistory();
      let buffer = getAiBuffer().filter(item => !hist.includes(item));

      if (buffer.length >= 10) {
        const chosenTen = buffer.slice(0, 10);
        const remaining = buffer.slice(10);
        setAiBuffer(remaining);
        segments = buildSegmentsFromPool(chosenTen);
        saveToHistory(segments);
        drawWheel();
        badge.className = "source-pill";
        badge.innerText = `✨ عقابات AI + Reddit جاهزة (متبقي ${remaining.length} بالمخزون)`;
        return;
      }

      const cooldownUntil = parseInt(safeGet("ai_cooldown_until", "0"), 10);
      const now = Date.now();
      const skipAi = now < cooldownUntil;

      reloadBtn.disabled = true;
      reloadBtn.innerText = "جاري التوليد... ⏳";
      badge.className = "source-pill";
      badge.innerText = skipAi
        ? "جاري جلب أفكار جديدة من Reddit والقائمة الموسّعة... 🌐"
        : "جاري جلب أفكار Reddit وتوليد عقابات بالذكاء الاصطناعي... ✨";

      try {
        const clientReddit = await fetchRedditClient();
        const res = await fetch("/api/wheel?t=" + now, {
          method: "POST",
          cache: "no-store",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ exclude: hist, reddit: clientReddit, skip_ai: skipAi })
        });
        const data = await res.json();

        if (data.source === "ai+reddit" || data.source === "ai") {
          safeSet("ai_cooldown_until", "0");
          const allAiItems = data.pool || [];
          const chosenTen = allAiItems.slice(0, 10);
          const extraItems = allAiItems.slice(10);
          setAiBuffer(extraItems);
          segments = buildSegmentsFromPool(chosenTen);
          saveToHistory(segments);
          drawWheel();
          badge.className = "source-pill";
          badge.innerText = data.source === "ai+reddit"
            ? `✨ ذكاء اصطناعي + Reddit (حُفظ ${extraItems.length} إضافية)`
            : `✨ ذكاء اصطناعي (حُفظ ${extraItems.length} إضافية)`;
        } else {
          if ((data.reason || "").includes("429") && !skipAi) {
            safeSet("ai_cooldown_until", String(now + 25000));
          }
          segments = buildSegmentsFromPool(data.pool || []);
          saveToHistory(segments);
          drawWheel();
          badge.className = "source-pill warn";
          if (skipAi) {
            const secLeft = Math.max(1, Math.ceil((cooldownUntil - now) / 1000));
            badge.innerText = `🌐 أفكار Reddit + القائمة الموسّعة (يتجدد AI خلال ${secLeft}ث)`;
          } else {
            badge.innerText = data.source === "reddit+backup"
              ? "🌐 أفكار Reddit + القائمة الموسّعة"
              : "📦 القائمة الموسّعة (" + (data.reason || "تهدئة مؤقتة") + ")";
          }
        }
      } catch (e) {
        segments = buildSegmentsFromPool(BACKUP_CLIENT_POOL);
        drawWheel();
        badge.className = "source-pill warn";
        badge.innerText = "📦 وضع عدم الاتصال (القائمة المحلية)";
      } finally {
        reloadBtn.disabled = false;
        reloadBtn.innerText = "تغيير العقابات 🔄";
      }
    }

    function drawWheel() {
      const canvas = document.getElementById("wheelCanvas");
      if (!canvas) return;
      const dpr = Math.min(window.devicePixelRatio || 1, 3);
      if (canvas.width !== 400 * dpr) {
        canvas.width = 400 * dpr;
        canvas.height = 400 * dpr;
      }
      const ctx = canvas.getContext("2d");
      ctx.save();
      ctx.scale(dpr, dpr);

      const num = segments.length;
      if (num === 0) {
        ctx.restore();
        return;
      }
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
        ctx.font = "bold 17px Tahoma, sans-serif";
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
      ctx.restore();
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
      document.getElementById("manualCopyWheel").style.display = "none";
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
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 5);
        const code = encodeData({ id, opt1: item.opt1, opt2: item.opt2 });
        const link = `${window.location.origin}/?pick=${code}`;
        title.innerText = "🎴 وقعت في ورطة مزدوجة!";
        text.innerText = "أرسل الرابط السري للطرف الآخر ليختار بنفسه بين بطاقتين مغلقتين:";
        textToCopy = link;
        copyBtn.innerText = "نسخ الرابط 🔗";
      }
    }

    function copyAction() {
      copyTextSafe(textToCopy, "✅ تم النسخ!", "manualCopyWheel");
    }

    function chooseCard(num) {
      if (!pickPayload) return;
      const key = "picked_" + pickPayload.id;
      if (safeGet(key, null)) return;
      clearInterval(countdownInterval);
      document.getElementById("pickTimerBadge").style.display = "none";
      safeSet(key, String(num));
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
      copyTextSafe(chosenPunishmentRaw, "✅ تم نسخ العقاب!", "manualCopyPick");
    }
  </script>
</body>
</html>"""

# ---------- إعدادات الميزانية الزمنية ----------
TOTAL_BUDGET = 7.5        # أقصى زمن كلي لـ get_wheel_data (ثانية)
RESPONSE_RESERVE = 0.35   # زمن محجوز لتجميع الرد وإرساله
HEDGE_DELAY = 2.5         # إن تأخر نموذج أكثر من هذا نطلق النموذج التالي بالتوازي
PER_CALL_MAX = 5.5        # أقصى مهلة لطلب واحد

# ---------- ذاكرة مؤقتة (تعيش طالما الـ instance دافئة على Vercel) ----------
_LOCK = threading.Lock()
_MODEL_COOLDOWN = {}      # model -> وقت انتهاء التهدئة (monotonic)
_REDDIT_CACHE = {}        # sub -> (timestamp, [titles])
_TRANSLATION_CACHE = {}   # english title -> arabic text
_AI_CACHE = []            # آخر عقابات ناجحة من الذكاء الاصطناعي
REDDIT_TTL = 900          # 15 دقيقة

REDDIT_SUBS = ["TruthOrDare", "WouldYouRather", "AskReddit", "couplememes",
               "NoStupidQuestions", "AskMen", "AskWomen"]
REDDIT_HOSTS = ["www.reddit.com", "old.reddit.com"]
REDDIT_BAD = re.compile(
    r"(sex|nude|porn|dick|cock|pussy|fuck|rape|suicid|kill|dead|death|died|cancer|nsfw|drug|racis)",
    re.I,
)

GEMINI_TARGETS = [
    ("gemini-3.5-flash-lite", "MINIMAL", True),
    ("gemini-3.1-flash-lite", "MINIMAL", True),
    ("gemma-4-26b-a4b-it", None, False),
    ("gemma-4-31b-it", None, False),
    ("gemini-3.8-flash", "LOW", True),
    ("gemini-4-hydrogen", "LOW", True),
]


def _left(deadline):
    return deadline - time.monotonic()


# ============================================================
#  1) Reddit
# ============================================================
def _clean_titles(posts):
    out = []
    for p in posts:
        d = p.get("data", {})
        title = html.unescape(str(d.get("title", ""))).strip()
        if d.get("stickied") or d.get("over_18"):
            continue
        if not (15 < len(title) < 110) or REDDIT_BAD.search(title):
            continue
        out.append(title)
    return list(dict.fromkeys(out))


def _fetch_one_sub(sub, host, read_timeout):
    headers = {
        "User-Agent": "web:roulette-fun-app:v9.0 (by /u/roulette_dev)",
        "Accept": "application/json",
    }
    try:
        res = requests.get(
            f"https://{host}/r/{sub}/hot.json",
            params={"limit": 30, "raw_json": 1},
            headers=headers,
            timeout=(1.0, read_timeout),
        )
        if res.status_code == 200:
            return sub, _clean_titles(res.json().get("data", {}).get("children", []))
    except Exception:
        pass
    return sub, []


def _cached_reddit(max_age):
    now = time.time()
    titles = []
    with _LOCK:
        for ts, items in _REDDIT_CACHE.values():
            if now - ts <= max_age:
                titles.extend(items)
    titles = list(dict.fromkeys(titles))
    random.shuffle(titles)
    return titles


def fetch_reddit_server(deadline=None, max_wait=1.4):
    fresh = _cached_reddit(REDDIT_TTL)
    if len(fresh) >= 8:
        return fresh[:6]

    budget = max_wait if deadline is None else min(max_wait, _left(deadline))
    if budget > 0.3:
        subs = random.sample(REDDIT_SUBS, 2)
        hosts = random.sample(REDDIT_HOSTS, 2)
        ex = ThreadPoolExecutor(max_workers=2)
        futures = [ex.submit(_fetch_one_sub, s, h, budget) for s, h in zip(subs, hosts)]
        try:
            for f in as_completed(futures, timeout=budget):
                sub, titles = f.result()
                if titles:
                    with _LOCK:
                        _REDDIT_CACHE[sub] = (time.time(), titles)
                    random.shuffle(titles)
                    return titles[:6]
        except FuturesTimeout:
            pass
        except Exception:
            pass
        finally:
            ex.shutdown(wait=False, cancel_futures=True)

    stale = _cached_reddit(24 * 3600)
    return stale[:6]


# ============================================================
#  2) الترجمة
# ============================================================
def _arabic_ratio(text):
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    ar = sum(1 for c in letters if "\u0600" <= c <= "\u06FF")
    return ar / len(letters)


def _is_good_arabic(text, original):
    text = (text or "").strip()
    return (
        len(text) > 6
        and "MYMEMORY" not in text.upper()
        and text.lower() != original.lower()
        and _arabic_ratio(text) >= 0.6
    )


def _translate_google(title, timeout):
    r = requests.get(
        "https://translate.googleapis.com/translate_a/single",
        params={"client": "gtx", "sl": "en", "tl": "ar", "dt": "t", "q": title},
        timeout=timeout,
    )
    if r.status_code == 200:
        data = r.json()
        return "".join(seg[0] for seg in data[0] if seg and seg[0])
    return ""


def _translate_mymemory(title, timeout):
    r = requests.get(
        "https://api.mymemory.translated.net/get",
        params={"q": title, "langpair": "en|ar"},
        timeout=timeout,
    )
    if r.status_code == 200:
        return r.json().get("responseData", {}).get("translatedText", "")
    return ""


def _frame_challenge(ar_text):
    ar_text = html.unescape(ar_text).strip().strip('"').strip()
    if len(ar_text) > 140:
        ar_text = ar_text[:137].rstrip() + "..."
    if ar_text.endswith(("؟", "?")):
        return random.choice([
            "أجب بصراحة تامة: {}",
            "سؤال صراحة بلا تهرّب: {}",
            "جاوب بدون تفكير طويل: {}",
        ]).format(ar_text)
    return random.choice([
        "تحدٍّ من الطرف الآخر: {}",
        "نفّذ هذا فوراً: {}",
    ]).format(ar_text)


def translate_single_title(title, timeout=1.6):
    cached = _TRANSLATION_CACHE.get(title)
    if cached:
        return cached
    for fn in (_translate_google, _translate_mymemory):
        try:
            ar = fn(title, timeout)
            if _is_good_arabic(ar, title):
                framed = _frame_challenge(ar)
                _TRANSLATION_CACHE[title] = framed
                return framed
        except Exception:
            continue
    return None


def translate_reddit_parallel(reddit_ideas, deadline=None, max_wait=2.2):
    if not reddit_ideas:
        return []
    budget = max_wait if deadline is None else min(max_wait, _left(deadline))
    if budget < 0.3:
        return []
    translated = []
    ex = ThreadPoolExecutor(max_workers=4)
    futures = [ex.submit(translate_single_title, t, min(1.6, budget)) for t in reddit_ideas[:4]]
    try:
        for f in as_completed(futures, timeout=budget):
            res = f.result()
            if res:
                translated.append(res)
    except Exception:
        pass
    finally:
        ex.shutdown(wait=False, cancel_futures=True)
    return translated


# ============================================================
#  3) Gemini / Gemma: تهدئة ذكية + سباق + حدود زمنية صارمة
# ============================================================
def _model_available(model):
    with _LOCK:
        return time.monotonic() >= _MODEL_COOLDOWN.get(model, 0)


def _set_cooldown(model, seconds):
    with _LOCK:
        _MODEL_COOLDOWN[model] = time.monotonic() + seconds


def _retry_after_seconds(res):
    try:
        ra = res.headers.get("Retry-After")
        if ra:
            return min(float(ra), 60)
    except Exception:
        pass
    try:
        for d in res.json().get("error", {}).get("details", []):
            delay = d.get("retryDelay")
            if delay:
                return min(float(str(delay).rstrip("s")), 60)
    except Exception:
        pass
    return 25.0


def _parse_items(raw):
    raw = raw.strip()
    raw = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw).strip()
    data = None
    try:
        data = json.loads(raw)
    except Exception:
        m = re.search(r"\[.*\]", raw, re.DOTALL)
        if m:
            try:
                data = json.loads(m.group(0))
            except Exception:
                data = None
    if isinstance(data, dict):
        data = next((v for v in data.values() if isinstance(v, list)), [])
    if not isinstance(data, list):
        return []
    cleaned = [str(x).strip() for x in data if len(str(x).strip()) > 5]
    return list(dict.fromkeys(cleaned))


def _call_model(model, lvl, is_gemini, prompt, api_key, timeout):
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
    headers = {"Content-Type": "application/json", "x-goog-api-key": api_key}
    gen_cfg = {"maxOutputTokens": 1800}
    if is_gemini:
        gen_cfg["responseMimeType"] = "application/json"
        if lvl:
            gen_cfg["thinkingConfig"] = {"thinkingLevel": lvl}
    payload = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": gen_cfg}

    try:
        res = requests.post(url, headers=headers, json=payload, timeout=(1.5, timeout))
    except requests.exceptions.Timeout:
        _set_cooldown(model, 3)
        return [], "تأخر الاستجابة", False
    except Exception as e:
        return [], type(e).__name__, False

    code = res.status_code
    if code == 200:
        try:
            candidates = res.json().get("candidates") or []
            if candidates:
                parts = candidates[0].get("content", {}).get("parts") or []
                text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
                items = _parse_items(text)
                if len(items) >= 10:
                    return items, "", False
        except Exception:
            pass
        return [], "رد غير مفهوم من النموذج", False
    if code == 429:
        _set_cooldown(model, _retry_after_seconds(res))
        return [], "تجاوز الحد المؤقت (429)", False
    if code in (401, 403):
        return [], f"خطأ في المفتاح ({code})", True
    if code == 400:
        body = res.text.lower()
        if "api key" in body or "api_key" in body:
            return [], "خطأ في المفتاح (400)", True
        _set_cooldown(model, 120)
        return [], "طلب غير مقبول لهذا النموذج (400)", False
    _set_cooldown(model, 6)
    return [], f"ضغط مؤقت ({code})", False


def _remember_ai(items):
    global _AI_CACHE
    with _LOCK:
        merged = list(dict.fromkeys(_AI_CACHE + items))
        _AI_CACHE = merged[-80:]


def _cached_ai(exclude_set, n=20):
    with _LOCK:
        pool = [x for x in _AI_CACHE if x not in exclude_set]
    random.shuffle(pool)
    return pool[:n]


def generate_ai_punishments(exclude_list, reddit_ideas, deadline=None):
    api_key = GEMINI_API_KEY.strip().strip('"').strip("'")
    if not api_key:
        return [], "لا يوجد مفتاح GEMINI_API_KEY"
    if deadline is None:
        deadline = time.monotonic() + 6.5

    chosen_themes = random.sample(CREATIVE_CATEGORIES, 3)

    reddit_section = ""
    if reddit_ideas:
        n = min(6, len(reddit_ideas))
        reddit_section = (
            f"استلهم {n} تحديات من هذه الأفكار الحقيقية المأخوذة من Reddit عبر تعريبها بأسلوب عربي ممتع للدردشة "
            f"(لا تترجم حرفياً بل أعد صياغتها كتحدٍّ بين شخصين)، وابتكر الباقي من إبداعك:\n- "
            + "\n- ".join(reddit_ideas[:6])
            + "\n\n"
        )

    avoid_text = ""
    if exclude_list:
        avoid_text = "ممنوع تكرار هذه التحديات السابقة:\n- " + "\n- ".join(exclude_list[-15:])

    prompt = (
        "أنت مصمم لعبة روليت تحديات وعقابات مسلية ومبتكرة بين شخصين يتحدثان عبر الدردشة. "
        "اكتب 20 تحدياً أو عقاباً جديداً ومختلفاً تماماً تركز على:\n"
        f"1) {chosen_themes[0]}\n2) {chosen_themes[1]}\n3) {chosen_themes[2]}\n\n"
        f"{reddit_section}"
        "الشروط: كل تحدٍّ قصير (أقل من 15 كلمة)، قابل للتنفيذ فوراً عبر الدردشة أو الهاتف، "
        "غير مكرر ومليء بالمفاجأة والمرح، وباللغة العربية السلسة.\n"
        f"{avoid_text}\n"
        f"(رقم الجلسة للتنويع: {random.randint(1000, 9999)})\n"
        'أعد النتيجة بصيغة JSON Array فقط بدون أي نص إضافي هكذا: ["تحدي 1", "تحدي 2"]'
    )

    targets = [t for t in GEMINI_TARGETS if _model_available(t[0])]
    if not targets:
        return [], "كل النماذج في تهدئة مؤقتة (429)"

    ex = ThreadPoolExecutor(max_workers=len(targets))
    pending = {}
    idx = 0
    last_err = "تأخر الاستجابة"

    def launch():
        nonlocal idx
        model, lvl, is_g = targets[idx]
        idx += 1
        t = max(0.5, min(PER_CALL_MAX, _left(deadline)))
        pending[ex.submit(_call_model, model, lvl, is_g, prompt, api_key, t)] = model

    try:
        while True:
            rem = _left(deadline)
            if rem < 0.5:
                break
            if not pending:
                if idx >= len(targets):
                    break
                launch()
                continue
            wait_for = min(HEDGE_DELAY, rem) if idx < len(targets) else rem
            done, _ = wait(list(pending), timeout=wait_for, return_when=FIRST_COMPLETED)
            if not done:
                if idx < len(targets) and _left(deadline) > 1.0:
                    launch()
                elif _left(deadline) <= 0.05:
                    break
                continue
            for f in done:
                pending.pop(f, None)
                items, err, fatal = f.result()
                if items:
                    _remember_ai(items)
                    return items, ""
                last_err = err or last_err
                if fatal:
                    return [], err
    finally:
        ex.shutdown(wait=False, cancel_futures=True)

    return [], last_err


# ============================================================
#  4) مسارات التطبيق
# ============================================================
@app.route("/")
def index():
    return render_template_string(HTML_PAGE)


@app.route("/api/wheel", methods=["GET", "POST"])
def get_wheel_data():
    start = time.monotonic()
    deadline = start + TOTAL_BUDGET

    data = request.get_json(silent=True) or {}
    exclude_list = [str(x).strip() for x in (data.get("exclude") or []) if str(x).strip()][-40:]
    exclude_set = set(exclude_list)
    skip_ai = bool(data.get("skip_ai", False))
    reddit_ideas = [str(x).strip() for x in (data.get("reddit") or []) if len(str(x).strip()) > 10][:6]

    if not reddit_ideas:
        reddit_ideas = fetch_reddit_server(deadline=deadline - 4.0, max_wait=1.4)

    bg = ThreadPoolExecutor(max_workers=1)
    tr_future = None
    if reddit_ideas:
        tr_future = bg.submit(translate_reddit_parallel, reddit_ideas, deadline - 0.8, 2.4)

    pool, reason = [], ""
    ai_ok = False
    try:
        if skip_ai:
            reason = "تهدئة 25ث"
        else:
            pool, reason = generate_ai_punishments(exclude_list, reddit_ideas, deadline - RESPONSE_RESERVE)

        if len(pool) >= 10:
            ai_ok = True
            fresh = [x for x in pool if x not in exclude_set]
            if len(fresh) >= 10:
                pool = fresh
        else:
            cached = _cached_ai(exclude_set)
            if len(cached) >= 10:
                pool, ai_ok = cached, True
                reason = ((reason or "تهدئة") + " | من الذاكرة المؤقتة").strip(" |")

        translated = []
        if not ai_ok:
            if tr_future is not None:
                try:
                    translated = tr_future.result(timeout=max(0.05, _left(deadline) - RESPONSE_RESERVE))
                except Exception:
                    translated = []
            pool = list(pool) + translated
            source = "reddit+backup" if translated else "fallback"

            unused = [x for x in FALLBACK_POOL if x not in exclude_set and x not in pool]
            if len(unused) < 10:
                unused = [x for x in FALLBACK_POOL if x not in pool] or FALLBACK_POOL.copy()
            random.shuffle(unused)
            pool.extend(unused)
        else:
            source = "ai+reddit" if reddit_ideas else "ai"
    finally:
        bg.shutdown(wait=False, cancel_futures=True)

    pool = list(dict.fromkeys(pool))
    random.shuffle(pool)

    response = jsonify({"pool": pool, "source": source, "reason": reason})
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return response


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5050))
    app.run(host="0.0.0.0", port=port, debug=False)
