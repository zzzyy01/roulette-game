# -*- coding: utf-8 -*-
import os
import re
import json
import time
import html
import random
import threading
import requests
from concurrent.futures import ThreadPoolExecutor, as_completed
from concurrent.futures import TimeoutError as FuturesTimeout
from flask import Flask, render_template_string, jsonify, request

app = Flask(__name__)

FALLBACK_POOLS = {
    "ar": {
        "punishments": [
            "أرسل رسالة صوتية مدتها 10 ثوانٍ تغني فيها مقطعاً من أغنية عشوائية",
            "غيّر صورة حسابك الشخصية إلى صورة مضحكة يختارها الطرف الآخر لمدة ساعة",
            "اكتب اعترافاً صريحاً عن أول انطباع أخذته عن الطرف الآخر",
            "أرسل آخر صورة التقطتها في ألبوم الكاميرا بدون أي تعديل",
            "تحدث في الدردشة لمدة 5 دقائق باستخدام الإيموجي فقط بدون أي كلمة",
            "اكتب جملة مدح مبالغ فيها للطرف الآخر وكأنك تكتب قصيدة",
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
            "اكتب قصة خيالية من 3 أسطر يكون بطلها أنت والطرف الآخر",
            "أرسل رسالة صوتية وأنت تحاول إقناع الطرف الآخر بشراء قلم حبر عادي",
            "كشف السجل: اذكر آخر شيء بحثت عنه في يوتيوب أو جوجل اليوم"
        ],
        "random_questions": [
            "ما أغرب حلم رأيته مؤخراً وما زلت تتذكر تفاصيله؟",
            "لو استطعت العيش في أي حقبة تاريخية لمدة أسبوع، أي عصر تختار؟",
            "ما أكثر مهارة عشوائية تتمنى لو أنك تتقنها فوراً بدون تدريب؟",
            "ما الشيء البسيط الذي يفسد مزاجك فوراً مهما كنت سعيداً؟",
            "لو اضطررت لأكل وجبة واحدة فقط طوال حياتك، ماذا تختار؟",
            "ما أكثر موقف محرج تتذكره فجأة كلما حاولت النوم؟",
            "لو فزت بمليون دولار بشرط صرفها خلال 24 ساعة، ما أول شيء تشتريه؟",
            "ما الفيلم أو المسلسل الذي تتمنى لو تفقد ذاكرتك لتشاهده لأول مرة مجدداً؟",
            "ما أغرب عادة تقوم بها عندما تكون وحدك ولا يعرفها أحد؟",
            "لو كان لحياتك عنوان كتاب، ماذا سيكون اسمه الآن؟",
            "ما القرار العشوائي الذي اتخذته وغيّر مسار يومك أو حياتك بالكامل؟",
            "هل تفضل معرفة تاريخ مستقبلك أم القدرة على تغيير لحظة واحدة في الماضي؟",
            "ما أكثر معلومة غريبة تعرفها ولا تجد فرصة لذكرها في المحادثات؟",
            "لو أصبحت غير مرئي لمدة ساعتين فقط، ماذا ستفعل؟",
            "ما الصوت أو الرائحة التي تعيدك فوراً إلى ذكريات الطفولة؟",
            "ما أكثر شيء تشتريه دائماً رغم أنك لا تحتاجه فعلاً؟",
            "لو استطعت التحدث مع حيوان واحد لمدة 10 دقائق، أي حيوان تختار؟",
            "ما النصيحة التي سمعتها مرة واحدة ولم تنسها أبداً؟",
            "ما أكثر تطبيق على هاتفك تشعر أنه يسرق وقتك بلا فائدة؟",
            "لو اضطررت للانتقال للعيش في دولة أخرى غداً، أين تذهب؟"
        ],
        "couples_questions": [
            "ما أول لحظة شعرت فيها أنني شخص مختلف عن البقية بالنسبة لك؟",
            "ما أكثر تفصيل صغير في شخصيتي يلفت انتباهك ويجعلك تبتسم؟",
            "هل هناك شيء تخجل من طلبه مني رغم أنك تتمناه؟",
            "ما أكثر موقف شعرت فيه بالغيرة عليّ ولم تخبرني به وقتها؟",
            "لو كنا في سفر مفاجئ وحدنا الآن، ما المكان الذي تختاره لنا؟",
            "ما الصفة التي تحبها فيّ وتتمنى ألا تتغير أبداً؟",
            "ما أكثر رسالة أو كلمة قلتها لك وما زلت تتذكرها حتى اليوم؟",
            "كيف تصف علاقتنا في 3 كلمات فقط بدون تفكير طويل؟",
            "ما الشيء الذي أفعله بعفوية ويجعلك تشعر بالأمان والراحة؟",
            "لو أتيح لك قراءة أفكاري لمدة دقيقة، ما أول سؤال تريد معرفة إجابته؟",
            "ما أكثر عادة فيني تضحكك أو تراها لطيفة؟",
            "ما الذكرى التي جمعتنا وتتمنى أن تتكرر بنفس تفاصيلها؟",
            "ما أكثر شيء يزعجك عندما نختلف، وكيف تفضل أن أصالحك؟",
            "لو سألك شخص غريب عن أجمل شيء فيّ، بماذا ستجيبه؟",
            "هل هناك أغنية معينة تذكّرك بي كلما سمعتها؟ وما هي؟",
            "ما الشيء الذي تتمنى أن نجربه معاً لأول مرة قريباً؟",
            "متى تكون أكثر لحظة تشتاق فيها للحديث معي خلال يومك؟",
            "ما الوعد الصغير الذي تحب أن نتفق عليه بيننا اليوم؟",
            "ما أكثر لقب أو اسم تحب أن أناديك به؟",
            "بصراحة تامة: ما الذي جعلك تنجذب إليّ في البداية؟"
        ]
    },
    "en": {
        "punishments": [
            "Send a 10-second voice note singing a random song chorus",
            "Change your profile picture to a funny image chosen by the other person for 1 hour",
            "Write an honest confession about your very first impression of the other person",
            "Send the last photo in your camera roll without any edits",
            "Chat for the next 5 minutes using only emojis and zero words",
            "Write an overly dramatic poem praising the other person",
            "Send a 5-second voice note doing your best evil villain laugh",
            "Put the other person's name in your status with a crown 👑 for 2 hours",
            "Pick a song to dedicate to the other person right now and explain why",
            "List 3 things you like about the other person's personality in 20 seconds",
            "Send a sticker that describes your current mood with zero explanation",
            "Record a voice note acting like a news anchor announcing breaking news about the other person",
            "Send a screenshot of your top 3 most-used apps today",
            "Write a formal courtroom-style apology for something tiny you did recently",
            "Send a photo of the closest object next to you and explain its story in one line",
            "Speak in a completely different accent for your next 3 voice notes",
            "Let the other person pick a new nickname for you to use for the rest of the day",
            "Write a 3-sentence fictional story starring you and the other person",
            "Send a voice note trying to sell the other person an ordinary pen",
            "Search reveal: share the last thing you searched on YouTube or Google today"
        ],
        "random_questions": [
            "What is the weirdest dream you have had recently that you still remember?",
            "If you could live in any historical era for one week, which one would you choose?",
            "What random skill do you wish you could master instantly without practicing?",
            "What tiny thing can instantly ruin your mood no matter how happy you are?",
            "If you had to eat only one meal for the rest of your life, what would it be?",
            "What embarrassing moment randomly pops into your head when you try to sleep?",
            "If you won a million dollars but had to spend it in 24 hours, what is your first purchase?",
            "Which movie or TV show do you wish you could erase from your memory to watch again?",
            "What strange habit do you have when you are alone that nobody knows about?",
            "If your life were a book right now, what would its title be?",
            "What random decision ended up completely changing your day or life?",
            "Would you rather know your future or be able to change one moment from your past?",
            "What weird fact do you know that rarely comes up in conversation?",
            "If you turned invisible for just two hours, what would you actually do?",
            "What sound or smell instantly takes you back to your childhood?",
            "What is something you keep buying even though you never really need it?",
            "If you could talk to one animal for 10 minutes, which animal would you pick?",
            "What piece of advice did you hear once and never forget?",
            "Which app on your phone steals the most of your time?",
            "If you had to move to another country tomorrow, where would you go?"
        ],
        "couples_questions": [
            "When was the first moment you felt I was different from everyone else?",
            "What small detail about my personality always makes you smile?",
            "Is there something you are shy to ask me for even though you really want it?",
            "When was a time you felt jealous over me and didn't tell me?",
            "If we could take a surprise trip alone right now, where would you take us?",
            "What trait of mine do you love and hope never changes?",
            "What message or words I said to you do you still remember to this day?",
            "How would you describe us in just 3 words without overthinking?",
            "What is something I do naturally that makes you feel safe and comfortable?",
            "If you could read my mind for one minute, what is the first thing you'd check?",
            "What little habit of mine do you find funny or cute?",
            "Which memory of us do you wish you could relive with the exact same details?",
            "What bothers you most when we disagree, and how do you like me to make it up to you?",
            "If a stranger asked you about my best quality, what would you say?",
            "Is there a specific song that reminds you of me whenever you hear it?",
            "What is something new you really want us to try together soon?",
            "At what moment during your day do you miss talking to me the most?",
            "What small promise would you like us to make to each other today?",
            "What nickname do you love hearing me call you the most?",
            "Be completely honest: what first attracted you to me?"
        ]
    }
}

CREATIVE_CATEGORIES = {
    "ar": {
        "punishments": [
            "تحديات رسائل صوتية وتمثيل وتقليد أصوات أو لهجات",
            "مقالب دردشة خفيفة وتغيير حالة الحساب أو الصورة الشخصية مؤقتاً",
            "تحديات سرعة وارتجال خلال 15 ثانية فقط",
            "كشف أسرار الهاتف البسيطة مثل آخر صورة أو آخر بحث أو أكثر تطبيق استخداماً",
            "قيود تواصل مؤقتة مثل الكتابة بالإيموجي فقط أو بدون حرف معين"
        ],
        "random_questions": [
            "أسئلة خيالية طريفة ومواقف (ماذا لو) غير متوقعة",
            "أسئلة نفسية تكشف طريقة التفكير والعادات الغريبة",
            "أسئلة ذكريات ومواقف مضحكة أو محرجة من الحياة اليومية",
            "أسئلة اختيارات صعبة ومقارنات مسلية بين خيارين",
            "أسئلة ثقافة يومية وأذواق في الأفلام والأكل والسفر"
        ],
        "couples_questions": [
            "أسئلة مشاعر وانجذاب وأول انطباع بين شخصين",
            "أسئلة صراحة عميقة عن الغيرة والحدود والأمان العاطفي",
            "أسئلة رومانسية لطيفة عن الذكريات المشتركة والمستقبل",
            "أسئلة فضول جريئة ومحترمة تكشف ما لا يُقال عادةً في الدردشة",
            "أسئلة تفاصيل صغيرة عن الأشياء التي يحبها كل طرف في الآخر"
        ]
    },
    "en": {
        "punishments": [
            "Funny voice note challenges, acting, and voice/accent impressions",
            "Lighthearted chat pranks and temporary profile picture or status changes",
            "15-second speed and improvisation challenges",
            "Harmless phone reveals like last photo, last search, or top apps",
            "Temporary texting rules like emojis-only or avoiding a specific letter"
        ],
        "random_questions": [
            "Quirky 'what if' scenarios and imaginative hypotheticals",
            "Psychology questions revealing habits and thought patterns",
            "Funny or awkward everyday memories and stories",
            "Tough 'would you rather' dilemmas and fun comparisons",
            "Pop culture, food, travel, and movie preferences"
        ],
        "couples_questions": [
            "First impressions, attraction, and emotional sparks between two people",
            "Deep honesty about jealousy, boundaries, and feeling safe together",
            "Sweet romantic questions about shared memories and future plans",
            "Bold yet respectful curiosity questions rarely asked in normal chat",
            "Little details each person notices and loves about the other"
        ]
    }
}

HTML_PAGE = r"""<!DOCTYPE html>
<html lang="ar" dir="rtl">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no" />
  <title>فعاليات</title>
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
      justify-content: space-between;
      align-items: center;
      margin-bottom: 6px;
    }
    .pill-btn {
      background: rgba(51, 65, 85, 0.75);
      border: 1px solid #475569;
      color: #e2e8f0;
      padding: 6px 12px;
      border-radius: 20px;
      font-size: 12px;
      font-weight: bold;
      cursor: pointer;
    }
    .pill-btn:hover { background: rgba(71, 85, 105, 0.9); }
    h1 { color: #38bdf8; margin: 0 0 6px; font-size: 26px; }
    p.sub { color: #94a3b8; margin: 0 0 12px; font-size: 14px; }

    .mode-tabs {
      display: flex;
      gap: 8px;
      justify-content: center;
      margin-bottom: 10px;
      background: rgba(15, 23, 42, 0.75);
      padding: 6px;
      border-radius: 14px;
      border: 1px solid #334155;
    }
    .mode-btn {
      flex: 1;
      background: transparent;
      color: #94a3b8;
      border: none;
      padding: 9px 14px;
      border-radius: 10px;
      font-size: 14px;
      font-weight: bold;
      cursor: pointer;
      transition: all 0.2s;
    }
    .mode-btn.active {
      background: #0284c7;
      color: #ffffff;
      box-shadow: 0 3px 10px rgba(2, 132, 199, 0.35);
    }

    .sub-tabs {
      display: none;
      gap: 8px;
      justify-content: center;
      margin-bottom: 12px;
    }
    .sub-tabs.show { display: flex; }
    .sub-btn {
      flex: 1;
      background: rgba(30, 41, 59, 0.9);
      color: #cbd5e1;
      border: 1px solid #475569;
      padding: 8px 10px;
      border-radius: 10px;
      font-size: 13px;
      font-weight: bold;
      cursor: pointer;
      transition: all 0.2s;
    }
    .sub-btn.active {
      background: rgba(236, 72, 153, 0.22);
      border-color: #ec4899;
      color: #fbcfe8;
    }
    .sub-btn.active.random-active {
      background: rgba(16, 185, 129, 0.2);
      border-color: #10b981;
      color: #a7f3d0;
    }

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
    <button id="langToggleBtn" class="pill-btn" onclick="toggleLanguage()">🌐 EN</button>
    <button id="soundToggleBtn" class="pill-btn" onclick="toggleSound()">🔊 الصوت مفعل</button>
  </div>

  <div id="wheelView" style="text-align:center; width:100%; max-width:420px;">
    <h1 id="appTitle">🎡 فعاليات</h1>
    <p id="subTitle" class="sub">أدِر العجلة لتحصل على عقاب عشوائي للطرف الآخر</p>

    <div class="mode-tabs">
      <button id="tabPunishments" class="mode-btn active" onclick="selectMainTab('punishments')">🎯 عقابات</button>
      <button id="tabQuestions" class="mode-btn" onclick="selectMainTab('questions')">❓ أسئلة</button>
    </div>

    <div id="questionSubTabs" class="sub-tabs">
      <button id="subRandom" class="sub-btn active random-active" onclick="selectQuestionSub('random_questions')">🎲 أسئلة عشوائية</button>
      <button id="subCouples" class="sub-btn" onclick="selectQuestionSub('couples_questions')">❤️ أسئلة خاصة (حبايب)</button>
    </div>

    <div id="sourceBadge" class="source-pill">جاري تجهيز الفعالية...</div>

    <div class="wheel-box">
      <div class="pointer"></div>
      <canvas id="wheelCanvas"></canvas>
    </div>

    <div class="controls">
      <button id="spinBtn" class="main-btn" onclick="spinWheel()">أدِر العجلة 🎯</button>
      <button id="reloadBtn" class="main-btn secondary" onclick="loadWheel()">تغيير القائمة 🔄</button>
    </div>

    <div id="resultCard" class="result-card">
      <div id="directTimerBadge" class="timer-badge" style="display:none;">⏱️ وقت التنفيذ: 60 ثانية</div>
      <h3 id="resultTitle" style="margin:0 0 8px; color:#f43f5e;"></h3>
      <p id="resultText" style="font-size:17px; line-height:1.6; margin:0 0 12px;"></p>
      <button id="copyBtn" class="main-btn copy-btn" onclick="copyAction()">نسخ 📋</button>
      <input id="manualCopyWheel" class="manual-copy-box" type="text" readonly onclick="this.select()" />
    </div>
  </div>

  <div id="pickView" style="display:none; text-align:center; max-width:400px; width:100%;">
    <h1 id="pickTitle">🎴 اختر مصيرك بنفسك</h1>
    <p id="pickSub" class="sub">اضغط على بطاقة واحدة فقط للكشف (البطاقة الأخرى ستحترق فوراً)</p>
    <div id="pickTimerBadge" class="timer-badge">⏳ اختر خلال: 15 ثانية</div>

    <div class="cards-grid">
      <div id="card1" class="secret-card" onclick="chooseCard(1)">بطاقة 1 ❓</div>
      <div id="card2" class="secret-card" onclick="chooseCard(2)">بطاقة 2 ❓</div>
    </div>

    <div id="pickResultBox" class="result-card" style="display:none; margin: 20px auto 0;">
      <p id="chosenPunishmentText" style="font-size:16px; line-height:1.6; margin-top:0;"></p>
      <button id="pickCopyBtn" class="main-btn copy-btn" onclick="copyChosen()">نسخ 📋</button>
      <input id="manualCopyPick" class="manual-copy-box" type="text" readonly onclick="this.select()" />
      <button id="pickBackBtn" class="main-btn secondary" style="margin-top:10px; width:100%;" onclick="window.location.href='/'">الانتقال لعجلة الفعاليات 🎡</button>
    </div>
  </div>

  <div id="errorView" class="result-card" style="display:none; margin-top:40px;">
    <h3 id="errTitle" style="color:#f43f5e; margin-top:0;">⚠️ رابط البطاقة غير مكتمل</h3>
    <p id="errSub" style="color:#cbd5e1; font-size:15px; line-height:1.6;">يبدو أن الرابط انقطع أثناء النسخ في الدردشة. اطلب من الطرف الآخر إعادة إرساله أو افتح العجلة الرئيسية.</p>
    <button id="errBackBtn" class="main-btn" style="width:100%;" onclick="window.location.href='/'">فتح عجلة الفعاليات 🎡</button>
  </div>

  <script>
    const I18N = {
      ar: {
        pageTitle: "فعاليات",
        appTitle: "🎡 فعاليات",
        langBtn: "🌐 EN",
        soundOn: "🔊 الصوت مفعل",
        soundOff: "🔇 مكتوم",
        tabPunishments: "🎯 عقابات",
        tabQuestions: "❓ أسئلة",
        subRandom: "🎲 أسئلة عشوائية",
        subCouples: "❤️ أسئلة خاصة (حبايب)",
        subTitles: {
          punishments: "أدِر العجلة لتحصل على عقاب عشوائي للطرف الآخر",
          random_questions: "أدِر العجلة لتحصل على سؤال عشوائي ممتع من Reddit",
          couples_questions: "أدِر العجلة لتحصل على سؤال خاص وصريح للأحبة ❤️"
        },
        spinBtn: "أدِر العجلة 🎯",
        reloadBtn: "تغيير القائمة 🔄",
        loadingBtn: "جاري التوليد... ⏳",
        loadingBadge: "جاري جلب أفكار Reddit وتوليد القائمة... ✨",
        bufferReady: (n) => `✨ جاهز من المخزون (متبقي ${n})`,
        aiRedditBadge: (prov, n) => `✨ ذكاء اصطناعي${prov} + Reddit (حُفظ ${n} إضافية)`,
        aiOnlyBadge: (prov, n) => `✨ ذكاء اصطناعي${prov} (حُفظ ${n} إضافية)`,
        redditBackupBadge: "🌐 أفكار Reddit + القائمة الموسّعة",
        fallbackBadge: (r) => `📦 القائمة الموسّعة (${r})`,
        offlineBadge: "📦 وضع عدم الاتصال (القائمة المحلية)",
        segPunish: (i) => `عقاب #${i}`,
        segQuestion: (i) => `سؤال #${i}`,
        segChoiceP1: "اختر بين 2 🎴",
        segChoiceP2: "ورطة مزدوجة 🎴",
        segChoiceQ1: "اختر سؤال 🎴",
        segChoiceQ2: "سؤال سري 🎴",
        resTitleP: "🎯 العقاب الذي ظهر:",
        resTitleQ: "❓ السؤال العشوائي:",
        resTitleC: "❤️ السؤال الخاص:",
        copyP: "نسخ العقاب 📋",
        copyQ: "نسخ السؤال 📋",
        copyLink: "نسخ الرابط 🔗",
        doubleTitleP: "🎴 وقعت في ورطة مزدوجة!",
        doubleTitleQ: "🎴 بطاقتا أسئلة سريّتان!",
        doubleDesc: "أرسل الرابط السري للطرف الآخر ليختار بنفسه بين بطاقتين مغلقتين:",
        timerExec: (s) => `⏱️ وقت التنفيذ: ${s} ثانية`,
        timerAns: (s) => `⏱️ وقت الإجابة: ${s} ثانية`,
        timerDone: "⏰ انتهى الوقت!",
        copiedToast: "✅ تم النسخ!",
        manualCopyToast: "اضغط مطولاً على المربع بالأسفل للنسخ",
        pickTitle: "🎴 اختر مصيرك بنفسك",
        pickSub: "اضغط على بطاقة واحدة فقط للكشف (البطاقة الأخرى ستحترق فوراً)",
        pickTimer: (s) => `⏳ اختر خلال: ${s} ثانية`,
        card1: "بطاقة 1 ❓",
        card2: "بطاقة 2 ❓",
        burned: "احترق هذا الخيار 🔥",
        chosenP: "عقابك المختار: ",
        chosenQ: "سؤالك المختار: ",
        pickCopyBtn: "نسخ 📋",
        pickBackBtn: "الانتقال لعجلة الفعاليات 🎡",
        errTitle: "⚠️ رابط البطاقة غير مكتمل",
        errSub: "يبدو أن الرابط انقطع أثناء النسخ في الدردشة. اطلب من الطرف الآخر إعادة إرساله أو افتح العجلة الرئيسية.",
        errBackBtn: "فتح عجلة الفعاليات 🎡"
      },
      en: {
        pageTitle: "Activities Wheel",
        appTitle: "🎡 Activities",
        langBtn: "🌐 عربي",
        soundOn: "🔊 Sound On",
        soundOff: "🔇 Muted",
        tabPunishments: "🎯 Dares",
        tabQuestions: "❓ Questions",
        subRandom: "🎲 Random",
        subCouples: "❤️ Couples",
        subTitles: {
          punishments: "Spin the wheel to get a random dare for the other player",
          random_questions: "Spin the wheel for a fun random question from Reddit",
          couples_questions: "Spin the wheel for a candid couples question ❤️"
        },
        spinBtn: "Spin Wheel 🎯",
        reloadBtn: "Refresh List 🔄",
        loadingBtn: "Generating... ⏳",
        loadingBadge: "Fetching Reddit ideas & generating list... ✨",
        bufferReady: (n) => `✨ Ready from cache (${n} left)`,
        aiRedditBadge: (prov, n) => `✨ AI${prov} + Reddit (${n} extra saved)`,
        aiOnlyBadge: (prov, n) => `✨ AI${prov} (${n} extra saved)`,
        redditBackupBadge: "🌐 Reddit Ideas + Extended List",
        fallbackBadge: (r) => `📦 Extended List (${r})`,
        offlineBadge: "📦 Offline Mode (Local List)",
        segPunish: (i) => `Dare #${i}`,
        segQuestion: (i) => `Question #${i}`,
        segChoiceP1: "Pick 1 of 2 🎴",
        segChoiceP2: "Double Dare 🎴",
        segChoiceQ1: "Pick Question 🎴",
        segChoiceQ2: "Secret Q 🎴",
        resTitleP: "🎯 Your Dare:",
        resTitleQ: "❓ Random Question:",
        resTitleC: "❤️ Couples Question:",
        copyP: "Copy Dare 📋",
        copyQ: "Copy Question 📋",
        copyLink: "Copy Secret Link 🔗",
        doubleTitleP: "🎴 Double Trouble!",
        doubleTitleQ: "🎴 Secret Question Cards!",
        doubleDesc: "Send this secret link so the other player picks between two hidden cards:",
        timerExec: (s) => `⏱️ Time to do it: ${s}s`,
        timerAns: (s) => `⏱️ Time to answer: ${s}s`,
        timerDone: "⏰ Time's up!",
        copiedToast: "✅ Copied!",
        manualCopyToast: "Long-press the box below to copy",
        pickTitle: "🎴 Choose Your Fate",
        pickSub: "Tap only ONE card to reveal it (the other card burns immediately)",
        pickTimer: (s) => `⏳ Pick within: ${s}s`,
        card1: "Card 1 ❓",
        card2: "Card 2 ❓",
        burned: "Burned 🔥",
        chosenP: "Your dare: ",
        chosenQ: "Your question: ",
        pickCopyBtn: "Copy 📋",
        pickBackBtn: "Go to Activities Wheel 🎡",
        errTitle: "⚠️ Incomplete Card Link",
        errSub: "Looks like the link got cut off in chat. Ask the other player to resend it or open the main wheel.",
        errBackBtn: "Open Activities Wheel 🎡"
      }
    };

    const BACKUP_CLIENT_POOLS = {
      ar: {
        punishments: [
          "أرسل رسالة صوتية مدتها 10 ثوانٍ تغني فيها مقطعاً من أغنية عشوائية",
          "غيّر صورة حسابك الشخصية إلى صورة مضحكة يختارها الطرف الآخر لمدة ساعة",
          "اكتب اعترافاً صريحاً عن أول انطباع أخذته عن الطرف الآخر",
          "أرسل آخر صورة التقطتها في ألبوم الكاميرا بدون أي تعديل",
          "تحدث في الدردشة لمدة 5 دقائق باستخدام الإيموجي فقط بدون أي كلمة",
          "اكتب جملة مدح مبالغ فيها للطرف الآخر وكأنك تكتب قصيدة",
          "أرسل رسالة صوتية وأنت تضحك ضحكة شريرة لمدة 5 ثوانٍ",
          "اكتب اسم الطرف الآخر في حالتك (Status) مع رمز تاج 👑 لمدة ساعتين",
          "اختر أغنية تهديها للطرف الآخر الآن واشرح سبب اختيارك",
          "كشف السجل: اذكر آخر شيء بحثت عنه في يوتيوب أو جوجل اليوم"
        ],
        random_questions: [
          "ما أغرب حلم رأيته مؤخراً وما زلت تتذكر تفاصيله؟",
          "لو استطعت العيش في أي حقبة تاريخية لمدة أسبوع، أي عصر تختار؟",
          "ما أكثر مهارة عشوائية تتمنى لو أنك تتقنها فوراً بدون تدريب؟",
          "ما الشيء البسيط الذي يفسد مزاجك فوراً مهما كنت سعيداً؟",
          "لو اضطررت لأكل وجبة واحدة فقط طوال حياتك، ماذا تختار؟",
          "ما أكثر موقف محرج تتذكره فجأة كلما حاولت النوم؟",
          "ما الفيلم أو المسلسل الذي تتمنى لو تفقد ذاكرتك لتشاهده لأول مرة مجدداً؟",
          "ما أغرب عادة تقوم بها عندما تكون وحدك ولا يعرفها أحد؟",
          "لو أصبحت غير مرئي لمدة ساعتين فقط، ماذا ستفعل؟",
          "ما أكثر تطبيق على هاتفك تشعر أنه يسرق وقتك بلا فائدة؟"
        ],
        couples_questions: [
          "ما أول لحظة شعرت فيها أنني شخص مختلف عن البقية بالنسبة لك؟",
          "ما أكثر تفصيل صغير في شخصيتي يلفت انتباهك ويجعلك تبتسم؟",
          "هل هناك شيء تخجل من طلبه مني رغم أنك تتمناه؟",
          "ما أكثر موقف شعرت فيه بالغيرة عليّ ولم تخبرني به وقتها؟",
          "ما الصفة التي تحبها فيّ وتتمنى ألا تتغير أبداً؟",
          "ما أكثر رسالة أو كلمة قلتها لك وما زلت تتذكرها حتى اليوم؟",
          "كيف تصف علاقتنا في 3 كلمات فقط بدون تفكير طويل؟",
          "هل هناك أغنية معينة تذكّرك بي كلما سمعتها؟ وما هي؟",
          "متى تكون أكثر لحظة تشتاق فيها للحديث معي خلال يومك؟",
          "بصراحة تامة: ما الذي جعلك تنجذب إليّ في البداية؟"
        ]
      },
      en: {
        punishments: [
          "Send a 10-second voice note singing a random song chorus",
          "Change your profile picture to a funny image chosen by the other person for 1 hour",
          "Write an honest confession about your very first impression of the other person",
          "Send the last photo in your camera roll without any edits",
          "Chat for the next 5 minutes using only emojis and zero words",
          "Write an overly dramatic poem praising the other person",
          "Send a 5-second voice note doing your best evil villain laugh",
          "Put the other person's name in your status with a crown 👑 for 2 hours",
          "Pick a song to dedicate to the other person right now and explain why",
          "Search reveal: share the last thing you searched on YouTube or Google today"
        ],
        random_questions: [
          "What is the weirdest dream you have had recently that you still remember?",
          "If you could live in any historical era for one week, which one would you choose?",
          "What random skill do you wish you could master instantly without practicing?",
          "What tiny thing can instantly ruin your mood no matter how happy you are?",
          "If you had to eat only one meal for the rest of your life, what would it be?",
          "What embarrassing moment randomly pops into your head when you try to sleep?",
          "Which movie or TV show do you wish you could erase from your memory to watch again?",
          "What strange habit do you have when you are alone that nobody knows about?",
          "If you turned invisible for just two hours, what would you actually do?",
          "Which app on your phone steals the most of your time?"
        ],
        couples_questions: [
          "When was the first moment you felt I was different from everyone else?",
          "What small detail about my personality always makes you smile?",
          "Is there something you are shy to ask me for even though you really want it?",
          "When was a time you felt jealous over me and didn't tell me?",
          "What trait of mine do you love and hope never changes?",
          "What message or words I said to you do you still remember to this day?",
          "How would you describe us in just 3 words without overthinking?",
          "Is there a specific song that reminds you of me whenever you hear it?",
          "At what moment during your day do you miss talking to me the most?",
          "Be completely honest: what first attracted you to me?"
        ]
      }
    };

    const colors = ["#e11d48", "#7c3aed", "#0284c7", "#059669", "#d97706", "#db2777", "#4f46e5", "#0d9488"];
    const memoryStore = {};
    let activeLang = "ar";
    let activeMode = "punishments";
    let lastQuestionSub = "random_questions";
    let segments = [];
    let currentAngle = 0;
    let isSpinning = false;
    let textToCopy = "";
    let chosenPunishmentRaw = "";
    let pickPayload = null;
    let countdownInterval = null;
    let audioCtx = null;
    let soundEnabled = true;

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

    function t() {
      return I18N[activeLang] || I18N.ar;
    }

    function applyLanguageUI() {
      const tr = t();
      document.documentElement.lang = activeLang;
      document.documentElement.dir = activeLang === "ar" ? "rtl" : "ltr";
      document.title = tr.pageTitle;

      document.getElementById("langToggleBtn").innerText = tr.langBtn;
      document.getElementById("soundToggleBtn").innerText = soundEnabled ? tr.soundOn : tr.soundOff;
      document.getElementById("appTitle").innerText = tr.appTitle;
      document.getElementById("tabPunishments").innerText = tr.tabPunishments;
      document.getElementById("tabQuestions").innerText = tr.tabQuestions;
      document.getElementById("subRandom").innerText = tr.subRandom;
      document.getElementById("subCouples").innerText = tr.subCouples;
      document.getElementById("spinBtn").innerText = tr.spinBtn;
      if (!document.getElementById("reloadBtn").disabled) {
        document.getElementById("reloadBtn").innerText = tr.reloadBtn;
      }
      document.getElementById("subTitle").innerText = tr.subTitles[activeMode] || tr.subTitles.punishments;

      document.getElementById("pickTitle").innerText = tr.pickTitle;
      document.getElementById("pickSub").innerText = tr.pickSub;
      document.getElementById("pickCopyBtn").innerText = tr.pickCopyBtn;
      document.getElementById("pickBackBtn").innerText = tr.pickBackBtn;
      document.getElementById("errTitle").innerText = tr.errTitle;
      document.getElementById("errSub").innerText = tr.errSub;
      document.getElementById("errBackBtn").innerText = tr.errBackBtn;

      const c1 = document.getElementById("card1");
      const c2 = document.getElementById("card2");
      if (c1 && !c1.classList.contains("revealed") && !c1.classList.contains("burned")) c1.innerText = tr.card1;
      if (c2 && !c2.classList.contains("revealed") && !c2.classList.contains("burned")) c2.innerText = tr.card2;
    }

    function toggleLanguage() {
      if (isSpinning) return;
      activeLang = activeLang === "ar" ? "en" : "ar";
      safeSet("faaliyat_lang", activeLang);
      applyLanguageUI();
      if (!pickPayload) {
        loadWheel();
      }
    }

    function toggleSound() {
      soundEnabled = !soundEnabled;
      document.getElementById("soundToggleBtn").innerText = soundEnabled ? t().soundOn : t().soundOff;
    }

    function selectMainTab(tab) {
      if (isSpinning) return;
      const pBtn = document.getElementById("tabPunishments");
      const qBtn = document.getElementById("tabQuestions");
      const subTabs = document.getElementById("questionSubTabs");

      if (tab === "punishments") {
        pBtn.classList.add("active");
        qBtn.classList.remove("active");
        subTabs.classList.remove("show");
        activeMode = "punishments";
      } else {
        qBtn.classList.add("active");
        pBtn.classList.remove("active");
        subTabs.classList.add("show");
        activeMode = lastQuestionSub;
      }
      applyLanguageUI();
      loadWheel();
    }

    function selectQuestionSub(subMode) {
      if (isSpinning) return;
      lastQuestionSub = subMode;
      activeMode = subMode;
      const rBtn = document.getElementById("subRandom");
      const cBtn = document.getElementById("subCouples");
      if (subMode === "random_questions") {
        rBtn.className = "sub-btn active random-active";
        cBtn.className = "sub-btn";
      } else {
        cBtn.className = "sub-btn active";
        rBtn.className = "sub-btn";
      }
      applyLanguageUI();
      loadWheel();
    }

    function getHistory(mode, lang) {
      try {
        return JSON.parse(safeGet(`roulette_seen_v12_${lang}_${mode}`, "[]"));
      } catch (e) {
        return [];
      }
    }

    function saveToHistory(mode, lang, newSegments) {
      try {
        let hist = getHistory(mode, lang);
        newSegments.forEach(s => {
          if (s.text) hist.push(s.text);
          if (s.opt1) hist.push(s.opt1);
          if (s.opt2) hist.push(s.opt2);
        });
        hist = Array.from(new Set(hist)).slice(-60);
        safeSet(`roulette_seen_v12_${lang}_${mode}`, JSON.stringify(hist));
      } catch (e) {}
    }

    function getAiBuffer(mode, lang) {
      try {
        return JSON.parse(safeGet(`roulette_ai_buffer_v12_${lang}_${mode}`, "[]"));
      } catch (e) {
        return [];
      }
    }

    function setAiBuffer(mode, lang, list) {
      safeSet(`roulette_ai_buffer_v12_${lang}_${mode}`, JSON.stringify(list));
    }

    function buildSegmentsFromPool(pool, mode, lang) {
      const tr = I18N[lang] || I18N.ar;
      const cleanPool = Array.from(new Set((pool || []).filter(x => typeof x === "string" && x.trim().length > 4)));
      const fallbackList = (BACKUP_CLIENT_POOLS[lang] && BACKUP_CLIENT_POOLS[lang][mode]) || BACKUP_CLIENT_POOLS.ar.punishments;
      const backupShuffled = [...fallbackList].sort(() => Math.random() - 0.5);
      for (const item of backupShuffled) {
        if (cleanPool.length >= 10) break;
        if (!cleanPool.includes(item)) cleanPool.push(item);
      }
      const shuffled = cleanPool.slice(0, 10).sort(() => Math.random() - 0.5);
      const isQ = mode !== "punishments";
      const built = [];
      for (let i = 0; i < 6; i++) {
        built.push({
          type: "direct",
          label: isQ ? tr.segQuestion(i + 1) : tr.segPunish(i + 1),
          text: shuffled[i]
        });
      }
      built.push({
        type: "choice",
        label: isQ ? tr.segChoiceQ1 : tr.segChoiceP1,
        opt1: shuffled[6],
        opt2: shuffled[7]
      });
      built.push({
        type: "choice",
        label: isQ ? tr.segChoiceQ2 : tr.segChoiceP2,
        opt1: shuffled[8],
        opt2: shuffled[9]
      });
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
      const toast = document.getElementById("toast");
      toast.innerText = msg;
      toast.style.display = "block";
      setTimeout(() => { toast.style.display = "none"; }, 2500);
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
        showToast(t().manualCopyToast);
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

    async function fetchRedditClient(mode) {
      const subsByMode = {
        punishments: ["TruthOrDare", "WouldYouRather", "couplememes"],
        random_questions: ["AskReddit", "NoStupidQuestions", "CasualConversation", "WouldYouRather"],
        couples_questions: ["AskMen", "AskWomen", "couplememes", "dating", "relationships"]
      };
      const subs = subsByMode[mode] || subsByMode.punishments;
      const sub = subs[Math.floor(Math.random() * subs.length)];
      const ctrl = new AbortController();
      const timer = setTimeout(() => ctrl.abort(), 1100);
      try {
        const res = await fetch(`https://www.reddit.com/r/${sub}/hot.json?limit=25`, { signal: ctrl.signal });
        clearTimeout(timer);
        if (!res.ok) return [];
        const json = await res.json();
        const posts = (json.data && json.data.children) || [];
        const titles = posts
          .map(p => (p.data && p.data.title ? p.data.title.trim() : ""))
          .filter((title, idx) => {
            const d = posts[idx].data;
            return d && !d.stickied && !d.over_18 && title.length > 15 && title.length < 110;
          });
        return titles.sort(() => Math.random() - 0.5).slice(0, 6);
      } catch (e) {
        clearTimeout(timer);
        return [];
      }
    }

    activeLang = safeGet("faaliyat_lang", "ar") === "en" ? "en" : "ar";

    const params = new URLSearchParams(window.location.search);
    if (params.has("pick")) {
      try {
        pickPayload = decodeData(params.get("pick"));
        if (!pickPayload || !pickPayload.opt1 || !pickPayload.opt2) throw new Error("Invalid payload");
        if (pickPayload.lang === "en" || pickPayload.lang === "ar") {
          activeLang = pickPayload.lang;
        }
        applyLanguageUI();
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
        applyLanguageUI();
        document.getElementById("wheelView").style.display = "none";
        document.getElementById("errorView").style.display = "block";
      }
    } else {
      applyLanguageUI();
      loadWheel();
    }

    function startPickCountdown() {
      let timeLeft = 15;
      const badge = document.getElementById("pickTimerBadge");
      badge.innerText = t().pickTimer(timeLeft);
      countdownInterval = setInterval(() => {
        timeLeft--;
        badge.innerText = t().pickTimer(timeLeft);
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
      badge.innerText = activeMode === "punishments" ? t().timerExec(timeLeft) : t().timerAns(timeLeft);
      countdownInterval = setInterval(() => {
        timeLeft--;
        if (timeLeft > 0) {
          badge.innerText = activeMode === "punishments" ? t().timerExec(timeLeft) : t().timerAns(timeLeft);
        } else {
          clearInterval(countdownInterval);
          badge.innerText = t().timerDone;
        }
      }, 1000);
    }

    async function loadWheel() {
      if (isSpinning) return;
      const currentMode = activeMode;
      const currentLang = activeLang;
      const tr = I18N[currentLang] || I18N.ar;

      clearInterval(countdownInterval);
      document.getElementById("resultCard").style.display = "none";
      document.getElementById("manualCopyWheel").style.display = "none";
      const reloadBtn = document.getElementById("reloadBtn");
      const badge = document.getElementById("sourceBadge");

      const hist = getHistory(currentMode, currentLang);
      let buffer = getAiBuffer(currentMode, currentLang).filter(item => !hist.includes(item));

      if (buffer.length >= 10) {
        const chosenTen = buffer.slice(0, 10);
        const remaining = buffer.slice(10);
        setAiBuffer(currentMode, currentLang, remaining);
        segments = buildSegmentsFromPool(chosenTen, currentMode, currentLang);
        saveToHistory(currentMode, currentLang, segments);
        drawWheel();
        badge.className = "source-pill";
        badge.innerText = tr.bufferReady(remaining.length);
        return;
      }

      reloadBtn.disabled = true;
      reloadBtn.innerText = tr.loadingBtn;
      badge.className = "source-pill";
      badge.innerText = tr.loadingBadge;

      try {
        const clientReddit = await fetchRedditClient(currentMode);
        const res = await fetch("/api/wheel?t=" + Date.now(), {
          method: "POST",
          cache: "no-store",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ mode: currentMode, lang: currentLang, exclude: hist, reddit: clientReddit })
        });
        const data = await res.json();
        if (currentMode !== activeMode || currentLang !== activeLang) return;

        if (data.source === "ai+reddit" || data.source === "ai") {
          const allAiItems = data.pool || [];
          const chosenTen = allAiItems.slice(0, 10);
          const extraItems = allAiItems.slice(10);
          setAiBuffer(currentMode, currentLang, extraItems);
          segments = buildSegmentsFromPool(chosenTen, currentMode, currentLang);
          saveToHistory(currentMode, currentLang, segments);
          drawWheel();
          badge.className = "source-pill";
          const prov = data.provider ? ` (${data.provider})` : "";
          badge.innerText = data.source === "ai+reddit"
            ? tr.aiRedditBadge(prov, extraItems.length)
            : tr.aiOnlyBadge(prov, extraItems.length);
        } else {
          segments = buildSegmentsFromPool(data.pool || [], currentMode, currentLang);
          saveToHistory(currentMode, currentLang, segments);
          drawWheel();
          badge.className = "source-pill warn";
          badge.innerText = data.source === "reddit+backup"
            ? tr.redditBackupBadge
            : tr.fallbackBadge(data.reason || "backup");
        }
      } catch (e) {
        if (currentMode !== activeMode || currentLang !== activeLang) return;
        segments = buildSegmentsFromPool(BACKUP_CLIENT_POOLS[currentLang][currentMode], currentMode, currentLang);
        drawWheel();
        badge.className = "source-pill warn";
        badge.innerText = tr.offlineBadge;
      } finally {
        reloadBtn.disabled = false;
        reloadBtn.innerText = t().reloadBtn;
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
        ctx.font = "bold 16px Tahoma, sans-serif";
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
      const tr = t();
      const card = document.getElementById("resultCard");
      const title = document.getElementById("resultTitle");
      const text = document.getElementById("resultText");
      const copyBtn = document.getElementById("copyBtn");
      const timerBadge = document.getElementById("directTimerBadge");
      const isQ = activeMode !== "punishments";

      card.style.display = "block";

      if (item.type === "direct") {
        if (activeMode === "punishments") {
          title.innerText = tr.resTitleP;
          copyBtn.innerText = tr.copyP;
        } else if (activeMode === "couples_questions") {
          title.innerText = tr.resTitleC;
          copyBtn.innerText = tr.copyQ;
        } else {
          title.innerText = tr.resTitleQ;
          copyBtn.innerText = tr.copyQ;
        }
        text.innerText = item.text;
        textToCopy = item.text;
        startDirectCountdown();
      } else {
        timerBadge.style.display = "none";
        const id = Date.now().toString(36) + Math.random().toString(36).slice(2, 5);
        const code = encodeData({ id, mode: activeMode, lang: activeLang, opt1: item.opt1, opt2: item.opt2 });
        const link = `${window.location.origin}/?pick=${code}`;
        title.innerText = isQ ? tr.doubleTitleQ : tr.doubleTitleP;
        text.innerText = tr.doubleDesc;
        textToCopy = link;
        copyBtn.innerText = tr.copyLink;
      }
    }

    function copyAction() {
      copyTextSafe(textToCopy, t().copiedToast, "manualCopyWheel");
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
      const tr = t();
      if (withSound) playWinSound();
      const c1 = document.getElementById("card1");
      const c2 = document.getElementById("card2");
      const chosenText = num === 1 ? pickPayload.opt1 : pickPayload.opt2;
      chosenPunishmentRaw = chosenText;

      if (num === 1) {
        c1.className = "secret-card revealed";
        c1.innerText = chosenText;
        c2.className = "secret-card burned";
        c2.innerText = tr.burned;
      } else {
        c2.className = "secret-card revealed";
        c2.innerText = chosenText;
        c1.className = "secret-card burned";
        c1.innerText = tr.burned;
      }

      document.getElementById("pickResultBox").style.display = "block";
      const labelPrefix = pickPayload.mode && pickPayload.mode !== "punishments" ? tr.chosenQ : tr.chosenP;
      document.getElementById("chosenPunishmentText").innerText = labelPrefix + chosenText;
    }

    function copyChosen() {
      copyTextSafe(chosenPunishmentRaw, t().copiedToast, "manualCopyPick");
    }
  </script>
</body>
</html>"""

# ---------- الإعدادات والذاكرة المؤقتة ----------
TOTAL_BUDGET = 8.5
RESPONSE_RESERVE = 0.35
REDDIT_TTL = 900

_LOCK = threading.Lock()
_REDDIT_CACHE = {}
_TRANSLATION_CACHE = {}
_AI_CACHE = {}

REDDIT_SUBS_BY_MODE = {
    "punishments": ["TruthOrDare", "WouldYouRather", "couplememes"],
    "random_questions": ["AskReddit", "NoStupidQuestions", "CasualConversation", "WouldYouRather"],
    "couples_questions": ["AskMen", "AskWomen", "couplememes", "dating", "relationships"],
}
REDDIT_HOSTS = ["www.reddit.com", "old.reddit.com"]
REDDIT_BAD = re.compile(
    r"(sex|nude|porn|dick|cock|pussy|fuck|rape|suicid|kill|dead|death|died|cancer|nsfw|drug|racis)",
    re.I,
)


def _left(deadline):
    return deadline - time.monotonic()


def _clean_key(env_name):
    return os.environ.get(env_name, "").strip().strip('"').strip("'")


# ============================================================
#  1) جلب أفكار Reddit + تنسيق/ترجمة احتياطية حسب اللغة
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
        "User-Agent": "web:faaliyat-app:v12.0 (by /u/roulette_dev)",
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


def _cached_reddit(subs, max_age):
    now = time.time()
    titles = []
    with _LOCK:
        for sub in subs:
            entry = _REDDIT_CACHE.get(sub)
            if entry and (now - entry[0] <= max_age):
                titles.extend(entry[1])
    titles = list(dict.fromkeys(titles))
    random.shuffle(titles)
    return titles


def fetch_reddit_server(mode, deadline, max_wait=1.3):
    subs_pool = REDDIT_SUBS_BY_MODE.get(mode, REDDIT_SUBS_BY_MODE["punishments"])
    fresh = _cached_reddit(subs_pool, REDDIT_TTL)
    if len(fresh) >= 6:
        return fresh[:6]

    budget = min(max_wait, _left(deadline))
    if budget > 0.35:
        subs = random.sample(subs_pool, min(2, len(subs_pool)))
        hosts = random.sample(REDDIT_HOSTS, len(subs))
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
        except (FuturesTimeout, Exception):
            pass
        finally:
            ex.shutdown(wait=False, cancel_futures=True)

    return _cached_reddit(subs_pool, 24 * 3600)[:6]


def _arabic_ratio(text):
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    return sum(1 for c in letters if "\u0600" <= c <= "\u06FF") / len(letters)


def _latin_ratio(text):
    letters = [c for c in text if c.isalpha()]
    if not letters:
        return 0.0
    return sum(1 for c in letters if "a" <= c.lower() <= "z") / len(letters)


def _translate_single_title(title, mode, timeout=1.5):
    cache_key = f"ar:{mode}:{title}"
    cached = _TRANSLATION_CACHE.get(cache_key)
    if cached:
        return cached
    try:
        r = requests.get(
            "https://translate.googleapis.com/translate_a/single",
            params={"client": "gtx", "sl": "en", "tl": "ar", "dt": "t", "q": title},
            timeout=timeout,
        )
        if r.status_code == 200:
            ar = "".join(seg[0] for seg in r.json()[0] if seg and seg[0]).strip()
            if len(ar) > 6 and _arabic_ratio(ar) >= 0.6:
                ar = html.unescape(ar).strip('"').strip()
                if mode == "punishments":
                    framed = f"أجب بصراحة تامة: {ar}" if ar.endswith(("؟", "?")) else f"تحدٍّ من الطرف الآخر: {ar}"
                else:
                    framed = ar if ar.endswith(("؟", "?")) else f"{ar}؟"
                _TRANSLATION_CACHE[cache_key] = framed
                return framed
    except Exception:
        pass
    return None


def prepare_reddit_fallback(reddit_ideas, mode, lang, deadline):
    if not reddit_ideas:
        return []
    if lang == "en":
        out = []
        for t in reddit_ideas[:6]:
            clean = html.unescape(t).strip('"').strip()
            if mode == "punishments":
                out.append(f"Answer honestly: {clean}" if clean.endswith("?") else f"Dare: {clean}")
            else:
                out.append(clean if clean.endswith("?") else f"{clean}?")
        return out

    budget = min(2.0, _left(deadline))
    if budget < 0.35:
        return []
    translated = []
    ex = ThreadPoolExecutor(max_workers=4)
    futures = [ex.submit(_translate_single_title, t, mode, min(1.5, budget)) for t in reddit_ideas[:4]]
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
#  2) استخراج قائمة JSON نظيفة وبناء البرومبت حسب القسم واللغة
# ============================================================
def _parse_items(raw, lang):
    raw = (raw or "").strip()
    raw = re.sub(r"<think>.*?</think>", "", raw, flags=re.DOTALL).strip()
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

    cleaned = []
    for x in data:
        s = str(x).strip()
        if len(s) <= 5:
            continue
        if lang == "ar" and _arabic_ratio(s) < 0.5:
            continue
        if lang == "en" and _latin_ratio(s) < 0.5:
            continue
        cleaned.append(s)
    return list(dict.fromkeys(cleaned))


def _build_prompt(mode, lang, exclude_list, reddit_ideas):
    cats = CREATIVE_CATEGORIES[lang].get(mode, CREATIVE_CATEGORIES[lang]["punishments"])
    chosen_themes = random.sample(cats, 3)

    if lang == "en":
        if mode == "couples_questions":
            role_intro = (
                "You are designing a fun, candid, and romantic couples questions game for two people chatting online. "
                "Write 20 fresh, engaging couples questions focused on:\n"
            )
            reddit_hint = "Draw inspiration from these real Reddit ideas for {n} couples questions (rewrite naturally in English for chat), and invent the rest:\n- "
            rules = "Rules: Keep each question short (under 18 words), direct, ending with '?', warm, candid, and in natural English."
        elif mode == "random_questions":
            role_intro = (
                "You are designing a fun random conversation-starter game for two people chatting online. "
                "Write 20 fresh, quirky random questions focused on:\n"
            )
            reddit_hint = "Draw inspiration from these real Reddit ideas for {n} random questions (rewrite naturally for chat), and invent the rest:\n- "
            rules = "Rules: Keep each question short (under 18 words), direct, ending with '?', fun, and in natural English."
        else:
            role_intro = (
                "You are designing a fun online chat dares & activities wheel for two people. "
                "Write 20 fresh, creative dares/challenges focused on:\n"
            )
            reddit_hint = "Draw inspiration from these real Reddit ideas for {n} chat dares, and invent the rest:\n- "
            rules = "Rules: Keep each dare short (under 16 words), doable immediately over chat/phone, fun, and in natural English."

        reddit_section = ""
        if reddit_ideas:
            n = min(6, len(reddit_ideas))
            reddit_section = reddit_hint.format(n=n) + "\n- ".join(reddit_ideas[:6]) + "\n\n"

        avoid_text = ""
        if exclude_list:
            avoid_text = "Do NOT repeat any of these previous items:\n- " + "\n- ".join(exclude_list[-15:])

        return (
            f"{role_intro}"
            f"1) {chosen_themes[0]}\n2) {chosen_themes[1]}\n3) {chosen_themes[2]}\n\n"
            f"{reddit_section}"
            f"{rules}\n"
            f"{avoid_text}\n"
            f"(Random seed: {random.randint(1000, 9999)})\n"
            'Return ONLY a valid JSON Array of strings with no extra text, like: ["item 1", "item 2"]'
        )

    # Arabic prompt
    if mode == "couples_questions":
        role_intro = (
            "أنت مصمم لعبة أسئلة خاصة (أسئلة حبايب) صريحة ورومانسية وممتعة بين شخصين مقربين يتحدثان عبر الدردشة. "
            "اكتب 20 سؤالاً جديداً ومميزاً ومناسباً للأحبة يركّز على:\n"
        )
        reddit_hint = "استلهم {n} أسئلة خاصة للأحبة من هذه الأفكار الحقيقية المأخوذة من Reddit عبر إعادة صياغتها بأسلوب عربي رومانسي وصريح، وابتكر الباقي من إبداعك:\n- "
        rules = "الشروط: كل سؤال قصير (أقل من 16 كلمة)، بصيغة سؤال مباشر ينتهي بعلامة استفهام (؟)، صريح ولطيف وغير مبتذل وباللغة العربية السلسة."
    elif mode == "random_questions":
        role_intro = (
            "أنت مصمم لعبة أسئلة عشوائية مسلية ومبتكرة لفتح المحادثات بين شخصين عبر الدردشة. "
            "اكتب 20 سؤالاً عشوائياً جديداً وممتعاً يركّز على:\n"
        )
        reddit_hint = "استلهم {n} أسئلة عشوائية من هذه الأفكار الحقيقية المأخوذة من Reddit عبر تعريبها بأسلوب عربي شيّق للدردشة، وابتكر الباقي من إبداعك:\n- "
        rules = "الشروط: كل سؤال قصير (أقل من 16 كلمة)، بصيغة سؤال مباشر ينتهي بعلامة استفهام (؟)، ممتع ومليء بالفضول وباللغة العربية السلسة."
    else:
        role_intro = (
            "أنت مصمم لعبة فعاليات وعقابات مسلية ومبتكرة بين شخصين يتحدثان عبر الدردشة. "
            "اكتب 20 تحدياً أو عقاباً جديداً ومختلفاً تماماً يركّز على:\n"
        )
        reddit_hint = "استلهم {n} تحديات من هذه الأفكار الحقيقية المأخوذة من Reddit عبر تعريبها بأسلوب عربي ممتع للدردشة، وابتكر الباقي من إبداعك:\n- "
        rules = "الشروط: كل تحدٍّ قصير (أقل من 15 كلمة)، قابل للتنفيذ فوراً عبر الدردشة أو الهاتف، غير مكرر ومليء بالمرح وباللغة العربية السلسة."

    reddit_section = ""
    if reddit_ideas:
        n = min(6, len(reddit_ideas))
        reddit_section = reddit_hint.format(n=n) + "\n- ".join(reddit_ideas[:6]) + "\n\n"

    avoid_text = ""
    if exclude_list:
        avoid_text = "ممنوع تكرار هذه العناصر السابقة:\n- " + "\n- ".join(exclude_list[-15:])

    return (
        f"{role_intro}"
        f"1) {chosen_themes[0]}\n2) {chosen_themes[1]}\n3) {chosen_themes[2]}\n\n"
        f"{reddit_section}"
        f"{rules}\n"
        f"{avoid_text}\n"
        f"(رقم عشوائي للتنويع: {random.randint(1000, 9999)})\n"
        'أعد النتيجة بصيغة JSON Array فقط بدون أي مقدمات أو نص إضافي هكذا: ["عنصر 1", "عنصر 2"]'
    )


# ============================================================
#  3) السيرفرات: Groq (أساسي) -> OpenRouter -> Gemini (احتياطي)
# ============================================================
def _try_groq(prompt, lang, deadline):
    api_key = _clean_key("GROQ_API_KEY")
    if not api_key:
        return [], "", ""

    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }
    sys_msg = (
        "You are a party game designer. Reply with a valid JSON Array of English strings only."
        if lang == "en"
        else "أنت مصمم ألعاب فعاليات وأسئلة عربية. أجب بمصفوفة JSON Array صالحة فقط بدون أي شرح."
    )
    models = [
        ("openai/gpt-oss-120b", True),
        ("qwen/qwen3.8-27b", False),
        ("openai/gpt-oss-20b", True),
    ]
    last_err = ""
    for model, is_gpt_oss in models:
        rem = _left(deadline)
        if rem < 1.0:
            break
        payload = {
            "model": model,
            "messages": [
                {"role": "system", "content": sys_msg},
                {"role": "user", "content": prompt},
            ],
            "max_tokens": 1800,
            "temperature": 0.9,
        }
        if is_gpt_oss:
            payload["reasoning_effort"] = "low"
        try:
            res = requests.post(url, headers=headers, json=payload, timeout=(1.5, min(4.5, rem)))
            if res.status_code == 200:
                content = res.json()["choices"][0]["message"].get("content", "")
                items = _parse_items(content, lang)
                if len(items) >= 10:
                    return items, "Groq", ""
                last_err = "Groq parse"
            elif res.status_code in (401, 403):
                return [], "", f"Groq Auth ({res.status_code})"
            else:
                last_err = f"Groq ({res.status_code})"
        except requests.exceptions.Timeout:
            last_err = "Groq timeout"
        except Exception as e:
            last_err = f"Groq {type(e).__name__}"
    return [], "", last_err


def _try_openrouter(prompt, lang, deadline):
    api_key = _clean_key("OPENROUTER_API_KEY")
    if not api_key:
        return [], "", ""
    rem = _left(deadline)
    if rem < 1.2:
        return [], "", ""

    url = "https://openrouter.ai/api/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
        "X-Title": "Activities Game",
    }
    sys_msg = (
        "Reply with a valid JSON Array of English strings only."
        if lang == "en"
        else "أجب بمصفوفة JSON Array عربية فقط بدون أي نص إضافي."
    )
    payload = {
        "model": "openrouter/free",
        "messages": [
            {"role": "system", "content": sys_msg},
            {"role": "user", "content": prompt},
        ],
        "max_tokens": 1800,
        "temperature": 0.9,
    }
    try:
        res = requests.post(url, headers=headers, json=payload, timeout=(1.5, min(4.5, rem)))
        if res.status_code == 200:
            content = res.json()["choices"][0]["message"].get("content", "")
            items = _parse_items(content, lang)
            if len(items) >= 10:
                return items, "OpenRouter", ""
            return [], "", "OpenRouter parse"
        return [], "", f"OpenRouter ({res.status_code})"
    except Exception as e:
        return [], "", f"OpenRouter {type(e).__name__}"


def _try_gemini(prompt, lang, deadline):
    api_key = _clean_key("GEMINI_API_KEY")
    if not api_key:
        return [], "", ""

    headers = {"Content-Type": "application/json", "x-goog-api-key": api_key}
    targets = [
        ("gemini-3.5-flash-lite", "MINIMAL", True),
        ("gemini-3.1-flash-lite", "MINIMAL", True),
        ("gemma-4-26b-a4b-it", None, False),
        ("gemini-3.8-flash", "LOW", True),
    ]
    last_err = ""
    for model, lvl, is_gemini in targets:
        rem = _left(deadline)
        if rem < 1.0:
            break
        url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent"
        gen_cfg = {"maxOutputTokens": 1800}
        if is_gemini:
            gen_cfg["responseMimeType"] = "application/json"
            if lvl:
                gen_cfg["thinkingConfig"] = {"thinkingLevel": lvl}
        payload = {"contents": [{"parts": [{"text": prompt}]}], "generationConfig": gen_cfg}
        try:
            res = requests.post(url, headers=headers, json=payload, timeout=(1.5, min(3.5, rem)))
            if res.status_code == 200:
                candidates = res.json().get("candidates") or []
                if candidates:
                    parts = candidates[0].get("content", {}).get("parts") or []
                    text = "".join(p.get("text", "") for p in parts if not p.get("thought"))
                    items = _parse_items(text, lang)
                    if len(items) >= 10:
                        return items, "Gemini", ""
            else:
                last_err = f"Gemini ({res.status_code})"
        except requests.exceptions.Timeout:
            last_err = "Gemini timeout"
        except Exception:
            last_err = "Gemini error"
    return [], "", last_err


def _remember_ai(mode, lang, items):
    key = f"{lang}:{mode}"
    with _LOCK:
        prev = _AI_CACHE.get(key, [])
        _AI_CACHE[key] = list(dict.fromkeys(prev + items))[-80:]


def _cached_ai(mode, lang, exclude_set, n=20):
    key = f"{lang}:{mode}"
    with _LOCK:
        pool = [x for x in _AI_CACHE.get(key, []) if x not in exclude_set]
    random.shuffle(pool)
    return pool[:n]


# ============================================================
#  4) مسارات التطبيق
# ============================================================
@app.route("/")
def index():
    return render_template_string(HTML_PAGE)


@app.route("/api/wheel", methods=["GET", "POST"])
def get_wheel_data():
    deadline = time.monotonic() + TOTAL_BUDGET
    data = request.get_json(silent=True) or {}
    lang = "en" if data.get("lang") == "en" else "ar"
    mode = data.get("mode", "punishments")
    if mode not in FALLBACK_POOLS[lang]:
        mode = "punishments"

    exclude_list = [str(x).strip() for x in (data.get("exclude") or []) if str(x).strip()][-40:]
    exclude_set = set(exclude_list)
    reddit_ideas = [str(x).strip() for x in (data.get("reddit") or []) if len(str(x).strip()) > 10][:6]

    if not reddit_ideas:
        reddit_ideas = fetch_reddit_server(mode, deadline - 5.0, max_wait=1.3)

    prompt = _build_prompt(mode, lang, exclude_list, reddit_ideas)
    pool, provider, last_err = [], "", ""

    for fn in (_try_groq, _try_openrouter, _try_gemini):
        if _left(deadline) < 1.2:
            break
        items, prov, err = fn(prompt, lang, deadline - RESPONSE_RESERVE)
        if len(items) >= 10:
            pool, provider, last_err = items, prov, ""
            _remember_ai(mode, lang, items)
            break
        if err:
            last_err = err

    if len(pool) >= 10:
        fresh = [x for x in pool if x not in exclude_set]
        if len(fresh) >= 10:
            pool = fresh
        source = "ai+reddit" if reddit_ideas else "ai"
    else:
        cached = _cached_ai(mode, lang, exclude_set)
        if len(cached) >= 10:
            pool, provider = cached, ("Cache" if lang == "en" else "الذاكرة")
            source = "ai+reddit" if reddit_ideas else "ai"
        else:
            reddit_fb = prepare_reddit_fallback(reddit_ideas, mode, lang, deadline - RESPONSE_RESERVE)
            pool = list(reddit_fb)
            source = "reddit+backup" if reddit_fb else "fallback"
            fallback_list = FALLBACK_POOLS[lang][mode]
            unused = [x for x in fallback_list if x not in exclude_set and x not in pool]
            if len(unused) < 10:
                unused = [x for x in fallback_list if x not in pool] or fallback_list.copy()
            random.shuffle(unused)
            pool.extend(unused)

    pool = list(dict.fromkeys(pool))
    random.shuffle(pool)

    response = jsonify({
        "pool": pool,
        "source": source,
        "provider": provider,
        "reason": last_err or ("backup" if lang == "en" else "احتياطي")
    })
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
    return response


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 5050))
    app.run(host="0.0.0.0", port=port, debug=False)
