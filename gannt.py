import os
import tempfile
import threading
import tkinter as tk

try:
  import winsound

  HAS_WINSOUND = True
except ImportError:
  HAS_WINSOUND = False

try:
  from gtts import gTTS

  HAS_GTTS = True
except ImportError:
  HAS_GTTS = False

try:
  import pygame

  pygame.mixer.init()
  HAS_PYGAME = True
except Exception:
  HAS_PYGAME = False


class QualiFushaApp:

  def __init__(self, root):
    self.root = root
    self.root.title("مختبر الجودة - شرح مرئي وصوتي وكيفية الرسم")
    self.root.geometry("1060x770")
    self.root.configure(bg="#0f172a")

    self.voice_enabled = True
    self.view_mode = "explain"  # "explain" أو "draw_guide"
    self.audio_dir = tempfile.mkdtemp(prefix="quali_ar_")
    self.voice_btn = None
    self.play_btn = None
    self.mode_btn = None

    self.scenes = [
        {
            "title": "1. مخطط غانت (GANTT) - تخطيط المهام والزمن",
            "summary": (
                "التعريف: جدول بصري يوضح المهام ومدتها الزمنية. الهدف: معرفة"
                " موعد بدء كل مرحلة وانتهائها، ومتابعة التزام المصنع"
                " بالجدول الزمني."
            ),
            "voice_text": (
                "الجزء الأول: مخطط غانت. هو أداة تخطيط بصرية تعرض مراحل العمل"
                " ومدة كل مرحلة داخل المصنع، مثل طلب العميل، وورشة الهيكل،"
                " وورشة الطلاء، والتجميع النهائي، ومراقبة الجودة. يساعدك هذا"
                " المخطط على رؤية سير العمل ومعرفة ما إذا كان هناك تأخير أم"
                " أن الإنتاج يسير وفق الموعد المحدد."
            ),
            "draw_guide": (
                "كيفية رسم مخطط غانت: 1) ارسم جدولاً بمحور عمودي على اليسار"
                " يضم أسماء المراحل والمهام، ومحور أفقي في الأعلى يمثل الزمن"
                " بالأيام أو الأسابيع. 2) أمام كل مهمة، ارسم شريطاً أفقياً"
                " يبدأ من يوم الانطلاق وينتهي عند نهاية مدتها. 3) رتّب"
                " الأشرطة حسب تسلسل التنفيذ أو التداخل لتوضيح مدة كل خطوة"
                " بوضوح."
            ),
            "draw": self.draw_gantt,
        },
        {
            "title": "2. طريقة بيرت (PERT) - شبكة الأنشطة والمسار الحرج",
            "summary": (
                "التعريف: شبكة تربط بين الأنشطة وتوضح تسلسلها ومدتها. الهدف:"
                " تحديد المسار الحرج الذي لا يحتمل أي تأخير."
            ),
            "voice_text": (
                "الجزء الثاني: طريقة بيرت. توضح هذه الطريقة ارتباط المراحل"
                " ببعضها وتُبرز المسار الحرج باللون الأحمر. أي تأخير ولو"
                " ليوم واحد في مرحلة تقع على المسار الحرج يؤدي إلى تأخر"
                " تسليم المشروع بالكامل، بينما تملك المراحل الأخرى هامشاً"
                " زمنياً أوسع."
            ),
            "draw_guide": (
                "كيفية رسم شبكة بيرت: 1) ارسم دوائر أو مربعات تمثل المراحل"
                " أو المحطات مثل البداية والورشات والتسليم. 2) صل بينها"
                " بأسهم توضح اتجاه التتابع واكتب فوق كل سهم المدة الزمنية. 3)"
                " اجمع مدد كل مسار من البداية إلى النهاية، ثم لوّن أطول مسار"
                " زمنياً باللون الأحمر لأنه يمثل المسار الحرج."
            ),
            "draw": self.draw_pert,
        },
        {
            "title": "3. مخطط إيشيكاوا (5M) - تحليل أسباب العيوب",
            "summary": (
                "التعريف: مخطط يشبه هيكل السمكة لتصنيف الأسباب المحتملة"
                " للمشكلة. الهدف: حصر الأسباب في خمس فئات رئيسية دون إغفال أي"
                " جانب."
            ),
            "voice_text": (
                "الجزء الثالث: مخطط إيشيكاوا أو نموذج الخمس ميمات. عند ظهور"
                " عيب في منتج أو قطعة، نصنف الأسباب المحتملة في خمس فئات:"
                " المادة الأولية، والمعدات والآلات، والأيدي العاملة، ومحيط"
                " العمل، وطريقة العمل أو الإجراء المتبع."
            ),
            "draw_guide": (
                "كيفية رسم مخطط إيشيكاوا: 1) ارسم خطاً أفقياً طويلاً من"
                " اليسار إلى اليمين ليمثل العمود الفقري، وضع في رأسه على"
                " اليمين شكل العيب أو المشكلة. 2) ارسم فروعاً مائلة متصلة"
                " بالخط الأفقي للفئات الخمس: المادة الأولية، المعدات، الأيدي"
                " العاملة، المحيط، والطريقة. 3) أخرج فروعاً صغيرة من كل فئة"
                " تضم الأسباب الفرعية المحتملة."
            ),
            "draw": self.draw_ishikawa,
        },
        {
            "title": "4. مخطط باريتو (PARETO) - قاعدة 80 / 20 وترتيب الأولويات",
            "summary": (
                "التعريف: رسم يرتب العيوب تنازلياً مع النسبة التراكمية. الهدف:"
                " التركيز على الأسباب الأكثر تأثيراً التي تسبب أغلب المشاكل."
            ),
            "voice_text": (
                "الجزء الرابع: مخطط باريتو أو قاعدة ثمانين إلى عشرين. يوضح"
                " هذا المخطط أن نسبة محدودة من الأسباب الرئيسية هي المسؤولة"
                " عن الغالبية العظمى من المشاكل والعيوب. لذلك نبدأ بمعالجة"
                " المشكلات ذات النسبة الأعلى أولاً لتحقيق أسرع تحسن."
            ),
            "draw_guide": (
                "كيفية رسم مخطط باريتو: 1) رتّب أنواع العيوب أو الأسباب"
                " تنازلياً من الأكبر إلى الأصغر وليس ترتيباً عشوائياً. 2)"
                " ارسم أعمدة رأسية لكل سبب بحسب نسبته أو تكراره. 3) احسب"
                " النسبة التراكمية وارسم خطها المنحني مع خط أفقي عند 80%"
                " لتحديد الأسباب ذات الأولوية القصوى."
            ),
            "draw": self.draw_pareto,
        },
        {
            "title": "5. تقنية اللماذاات الخمس (5 WHY) - الوصول إلى الجذر الحقيقي",
            "summary": (
                "التعريف: طرح سؤال لماذا بشكل متسلسل عدة مرات. الهدف: الوصول"
                " إلى السبب الجذري للمشكلة لا الاكتفاء بمعالجة العرض الظاهري."
            ),
            "voice_text": (
                "الجزء الخامس: تقنية اللماذاات الخمس. عندما يقع خلل، نسأل"
                " لماذا خطوة بخطوة حتى نصل إلى السبب الجذري الحقيقي. فإذا"
                " عالجنا السبب الجذري، لن يتكرر الخلل مرة أخرى بإذن الله،"
                " بخلاف الاكتفاء بإصلاح أثره الظاهري فقط."
            ),
            "draw_guide": (
                "كيفية رسم سلسلة 5 لماذا: 1) اكتب المشكلة أو العرض الظاهري"
                " في الإطار الأول. 2) ارسم سهماً أو صندوقاً تالياً يطرح سؤال"
                " لماذا ويجيب عنه بناءً على الإجابة السابقة. 3) كرر التسلسل"
                " من أعلى إلى أسفل حتى تصل إلى السبب الجذري ثم ميّزه بلون"
                " واضح."
            ),
            "draw": self.draw_5why,
        },
        {
            "title": "6. عجلة ديمنغ (PDCA) - التحسين المستمر للجودة",
            "summary": (
                "التعريف: دورة مستمرة من أربع خطوات: خطط، نفّذ، تحقق، تصرّف."
                " الهدف: تطوير العمليات باستمرار وتعميم الحلول الناجحة."
            ),
            "voice_text": (
                "الجزء السادس: عجلة ديمنغ أو دورة بي دي سي إيه. تعتمد على"
                " التحسين المستمر عبر أربع خطوات: التخطيط ووضع الحل، ثم"
                " التنفيذ التجريبي، ثم التحقق ومراقبة النتائج، ثم التصرف"
                " بتعميم الحل الناجح وتوحيد الإجراء، ثم إعادة الدورة"
                " للارتقاء بالجودة."
            ),
            "draw_guide": (
                "كيفية رسم عجلة PDCA: 1) ارسم دائرة مقسمة إلى أربعة أرباع"
                " متساوية أو أربعة أسهم متصلة في حلقة مغلقة. 2) سمِّ الأرباع"
                " بالترتيب: خطط (Plan)، نفّذ (Do)، تحقق (Check)، تصرّف (Act)."
                " 3) ضع في المنتصف عنوان التحسين المستمر لتوضيح أن الدورة لا"
                " تتوقف عند مرحلة واحدة."
            ),
            "draw": self.draw_pdca,
        },
    ]

    self.current_scene = 0
    self.progress = 0.0
    self.playing = True

    header = tk.Frame(root, bg="#1e293b", pady=10)
    header.pack(fill=tk.X)

    self.title_lbl = tk.Label(
        header,
        text="",
        font=("Segoe UI", 15, "bold"),
        fg="#38bdf8",
        bg="#1e293b",
    )
    self.title_lbl.pack()

    self.desc_lbl = tk.Label(
        header,
        text="",
        font=("Segoe UI", 10, "bold"),
        fg="#f8fafc",
        bg="#1e293b",
        wraplength=1020,
        justify="center",
    )
    self.desc_lbl.pack(pady=(4, 0))

    self.audio_status_lbl = tk.Label(
        header,
        text="جاري تجهيز الشرح المرئي والصوتي...",
        font=("Segoe UI", 9, "bold"),
        fg="#34d399",
        bg="#1e293b",
    )
    self.audio_status_lbl.pack(pady=(4, 0))

    self.canvas = tk.Canvas(
        root, width=1020, height=400, bg="#0b1120", highlightthickness=0
    )
    self.canvas.pack(pady=8)

    self.guide_lbl = tk.Label(
        root,
        text="",
        font=("Segoe UI", 10, "bold"),
        fg="#a7f3d0",
        bg="#064e3b",
        pady=8,
        padx=14,
        wraplength=1000,
        justify="right",
    )
    self.guide_lbl.pack(fill=tk.X, padx=20, pady=(0, 6))

    self.sub_lbl = tk.Label(
        root,
        text="",
        font=("Segoe UI", 10),
        fg="#fde047",
        bg="#172554",
        pady=8,
        padx=14,
        wraplength=1000,
        justify="right",
    )
    self.sub_lbl.pack(fill=tk.X, padx=20, pady=(0, 8))

    controls = tk.Frame(root, bg="#0f172a")
    controls.pack(fill=tk.X, pady=4)

    btn_style = {
        "font": ("Segoe UI", 10, "bold"),
        "fg": "white",
        "bd": 0,
        "padx": 12,
        "pady": 8,
        "cursor": "hand2",
    }

    prev_btn = tk.Button(
        controls,
        text="⏮ السابق",
        bg="#334155",
        command=self.prev_scene,
        **btn_style,
    )
    prev_btn.pack(side=tk.LEFT, padx=12)

    self.play_btn = tk.Button(
        controls,
        text="⏸ إيقاف مؤقت",
        bg="#0284c7",
        command=self.toggle_play,
        **btn_style,
    )
    self.play_btn.pack(side=tk.LEFT, padx=6)

    replay_btn = tk.Button(
        controls,
        text="🔄 إعادة العرض",
        bg="#475569",
        command=self.replay_scene,
        **btn_style,
    )
    replay_btn.pack(side=tk.LEFT, padx=6)

    self.mode_btn = tk.Button(
        controls,
        text="✏️ صوت كيفية الرسم",
        bg="#0d9488",
        command=self.toggle_view_mode,
        **btn_style,
    )
    self.mode_btn.pack(side=tk.LEFT, padx=6)

    self.voice_btn = tk.Button(
        controls,
        text="🔊 الصوت: مفعل",
        bg="#7c3aed",
        command=self.toggle_voice,
        **btn_style,
    )
    self.voice_btn.pack(side=tk.LEFT, padx=6)

    test_btn = tk.Button(
        controls,
        text="🔔 اختبار السماعة",
        bg="#d97706",
        command=self.test_audio,
        **btn_style,
    )
    test_btn.pack(side=tk.LEFT, padx=6)

    next_btn = tk.Button(
        controls,
        text="التالي ⏭",
        bg="#10b981",
        command=self.next_scene,
        **btn_style,
    )
    next_btn.pack(side=tk.RIGHT, padx=12)

    self.step_lbl = tk.Label(
        controls,
        text="1 / 6",
        font=("Segoe UI", 11, "bold"),
        fg="#94a3b8",
        bg="#0f172a",
    )
    self.step_lbl.pack(side=tk.RIGHT, padx=10)

    self.load_scene(0)
    self.animate()

  def get_active_spoken_text(self, scene):
    if self.view_mode == "draw_guide":
      return scene["draw_guide"]
    return scene["voice_text"]

  def stop_audio(self):
    if HAS_PYGAME:
      try:
        pygame.mixer.music.stop()
        pygame.mixer.music.unload()
      except Exception:
        pass

  def play_beep(self):
    if os.name == "nt" and HAS_WINSOUND:
      try:
        winsound.MessageBeep(winsound.MB_OK)
      except Exception:
        pass

  def test_audio(self):
    self.play_beep()
    self.speak_arabic(
        f"test_{self.current_scene}",
        "اختبار الصوت في سماعة الرأس. إذا سمعت هذه العبارة فالصوت يعمل بنجاح.",
    )

  def speak_arabic(self, cache_key, text):
    self.stop_audio()
    print(f"\n[{self.view_mode.upper()}]:\n" + text + "\n")

    if not self.voice_enabled:
      self.audio_status_lbl.config(text="🔇 الصوت متوقف حالياً.")
      return

    if not (HAS_GTTS and HAS_PYGAME):
      self.audio_status_lbl.config(
          text=(
              "ℹ️ لتشغيل الصوت العربي عبر السماعة، ثبّت gTTS و pygame-ce من"
              " قائمة أدوات > إدارة الحزم."
          )
      )
      return

    mp3_path = os.path.join(self.audio_dir, f"{cache_key}.mp3")
    self.audio_status_lbl.config(text="🎙️ جاري تجهيز الصوت العربي...")

    def worker():
      try:
        if not os.path.exists(mp3_path):
          tts = gTTS(text=text, lang="ar", slow=False)
          tts.save(mp3_path)
        pygame.mixer.music.load(mp3_path)
        pygame.mixer.music.play()
        self.root.after(
            0,
            lambda: self.audio_status_lbl.config(
                text="🔊 يتم تشغيل الشرح الصوتي على السماعة."
            ),
        )
      except Exception as e:
        self.root.after(
            0,
            lambda err=str(e): self.audio_status_lbl.config(
                text="⚠️ تعذر تشغيل الصوت: " + err[:80]
            ),
        )

    threading.Thread(target=worker, daemon=True).start()

  def toggle_view_mode(self):
    if self.view_mode == "explain":
      self.view_mode = "draw_guide"
      if self.mode_btn:
        self.mode_btn.config(text="📘 صوت الشرح العام", bg="#2563eb")
    else:
      self.view_mode = "explain"
      if self.mode_btn:
        self.mode_btn.config(text="✏️ صوت كيفية الرسم", bg="#0d9488")

    scene = self.scenes[self.current_scene]
    spoken = self.get_active_spoken_text(scene)
    self.speak_arabic(f"scene_{self.current_scene}_{self.view_mode}", spoken)

  def toggle_voice(self):
    self.voice_enabled = not self.voice_enabled
    if self.voice_enabled:
      if self.voice_btn:
        self.voice_btn.config(text="🔊 الصوت: مفعل", bg="#7c3aed")
      scene = self.scenes[self.current_scene]
      spoken = self.get_active_spoken_text(scene)
      self.speak_arabic(f"scene_{self.current_scene}_{self.view_mode}", spoken)
    else:
      if self.voice_btn:
        self.voice_btn.config(text="🔇 الصوت: متوقف", bg="#475569")
      self.stop_audio()
      self.audio_status_lbl.config(text="🔇 الصوت متوقف حالياً.")

  def load_scene(self, idx):
    self.current_scene = idx % len(self.scenes)
    self.progress = 0.0
    self.playing = True
    if self.play_btn:
      self.play_btn.config(text="⏸ إيقاف مؤقت", bg="#0284c7")
    scene = self.scenes[self.current_scene]
    self.title_lbl.config(text=scene["title"])
    self.desc_lbl.config(text=scene["summary"])
    self.guide_lbl.config(text="✏️ " + scene["draw_guide"])
    self.sub_lbl.config(text="🎙️ الشرح التفصيلي: " + scene["voice_text"])
    self.step_lbl.config(text=f"{self.current_scene + 1} / {len(self.scenes)}")
    spoken = self.get_active_spoken_text(scene)
    self.speak_arabic(f"scene_{self.current_scene}_{self.view_mode}", spoken)

  def toggle_play(self):
    self.playing = not self.playing
    if self.play_btn:
      if self.playing:
        self.play_btn.config(text="⏸ إيقاف مؤقت", bg="#0284c7")
      else:
        self.play_btn.config(text="▶ متابعة", bg="#f59e0b")

  def replay_scene(self):
    self.progress = 0.0
    self.playing = True
    if self.play_btn:
      self.play_btn.config(text="⏸ إيقاف مؤقت", bg="#0284c7")
    scene = self.scenes[self.current_scene]
    spoken = self.get_active_spoken_text(scene)
    self.speak_arabic(f"scene_{self.current_scene}_{self.view_mode}", spoken)

  def next_scene(self):
    self.load_scene(self.current_scene + 1)

  def prev_scene(self):
    self.load_scene(self.current_scene - 1)

  def animate(self):
    if self.playing:
      self.progress = min(1.0, self.progress + 0.008)
      self.canvas.delete("all")
      self.scenes[self.current_scene]["draw"](self.progress)
      self.canvas.create_rectangle(0, 394, 1020, 400, fill="#1e293b", outline="")
      self.canvas.create_rectangle(
          0, 394, 1020 * self.progress, 400, fill="#38bdf8", outline=""
      )
    self.root.after(30, self.animate)

  def draw_gantt(self, p):
    c = self.canvas
    days = [f"اليوم {i}" for i in range(1, 9)]
    for i, d in enumerate(days):
      x = 275 + i * 87
      c.create_line(x, 34, x, 355, fill="#1e293b", width=2)
      c.create_text(
          x + 43, 20, text=d, fill="#94a3b8", font=("Segoe UI", 10, "bold")
      )

    tasks = [
        ("1. طلب العميل", 0, 1, "#38bdf8", "استلام المواصفات وجدولتها"),
        ("2. ورشة الهيكل", 1, 2, "#818cf8", "لحام الألواح وتشكيل الهيكل"),
        ("3. ورشة الطلاء", 3, 2, "#f472b6", "الطلاء الأساسي والوقائي"),
        ("4. التجميع النهائي", 5, 2, "#34d399", "تركيب المحرك واللوحة والتعليق"),
        ("5. مراقبة الجودة", 7, 1, "#fbbf24", "الفحص والاختبار قبل التسليم"),
    ]

    for idx, (name, start, dur, color, note) in enumerate(tasks):
      y = 60 + idx * 57
      c.create_text(
          260,
          y + 15,
          text=name,
          anchor="e",
          fill="#f8fafc",
          font=("Segoe UI", 11, "bold"),
      )
      task_p = max(0.0, min(1.0, (p - idx * 0.14) / 0.35))
      if task_p > 0:
        x1 = 275 + start * 87 + 4
        x2 = x1 + (dur * 87 - 8) * task_p
        c.create_rectangle(x1, y, x2, y + 30, fill=color, outline="")
        if task_p > 0.75:
          c.create_text(
              x2 + 10,
              y + 15,
              anchor="w",
              text=f"{dur} يوم - {note}",
              fill="#cbd5e1",
              font=("Segoe UI", 9, "bold"),
          )

  def draw_pert(self, p):
    c = self.canvas
    nodes = {
        "A": (125, 190, "البداية\n(0 يوم)", True),
        "B": (375, 95, "ورشة الهيكل\n(3 أيام)", True),
        "C": (375, 285, "تجهيز القطع\n(2 يوم)", False),
        "D": (640, 95, "ورشة الطلاء\n(4 أيام)", True),
        "E": (640, 285, "الإمداد\n(2 يوم)", False),
        "F": (880, 190, "التسليم\nالمجموع: 9 أيام", True),
    }
    edges = [
        ("A", "B", "3 أيام", True),
        ("A", "C", "2 يوم", False),
        ("B", "D", "4 أيام", True),
        ("C", "E", "2 يوم", False),
        ("D", "F", "2 أيام", True),
        ("E", "F", "1 يوم", False),
    ]
    for idx, (u, v, label, crit) in enumerate(edges):
      ep = max(0.0, min(1.0, (p - idx * 0.1) / 0.3))
      if ep > 0:
        x1, y1, _, _ = nodes[u]
        x2, y2, _, _ = nodes[v]
        cx = x1 + (x2 - x1) * ep
        cy = y1 + (y2 - y1) * ep
        col = "#ef4444" if crit else "#475569"
        w = 4 if crit else 2
        c.create_line(x1, y1, cx, cy, fill=col, width=w, arrow=tk.LAST)
        if ep > 0.7:
          c.create_text(
              (x1 + x2) / 2,
              (y1 + y2) / 2 - 14,
              text=label,
              fill=col,
              font=("Segoe UI", 10, "bold"),
          )

    for key, (x, y, txt, crit) in nodes.items():
      col = "#ef4444" if crit else "#334155"
      c.create_oval(
          x - 45, y - 45, x + 45, y + 45, fill="#1e293b", outline=col, width=3
      )
      c.create_text(
          x, y, text=txt, fill="white", font=("Segoe UI", 9, "bold"), justify="center"
      )

    if p > 0.65:
      c.create_text(
          510,
          368,
          text=(
              "المسار الحرج: البداية -> ورشة الهيكل -> ورشة الطلاء -> التسليم"
              " (9 أيام دون أي تأخير)"
          ),
          fill="#fca5a5",
          font=("Segoe UI", 10, "bold"),
      )

  def draw_ishikawa(self, p):
    c = self.canvas
    spine_x = 125 + 670 * min(1.0, p * 2.5)
    c.create_line(
        125, 195, spine_x, 195, fill="#38bdf8", width=5, arrow=tk.LAST
    )
    if p > 0.35:
      c.create_polygon(
          795, 148, 960, 195, 795, 242, fill="#ef4444", outline="white", width=2
      )
      c.create_text(
          855,
          195,
          text="عيب في\nالمنتج",
          fill="white",
          font=("Segoe UI", 10, "bold"),
      )

    branches = [
        (260, 195, 180, 62, "1. المادة الأولية", "جودة الخامات", "#f59e0b"),
        (460, 195, 380, 62, "2. المعدات", "ضبط الآلات والروبوتات", "#10b981"),
        (660, 195, 580, 62, "3. الأيدي العاملة", "التدريب والدقة", "#818cf8"),
        (320, 195, 240, 328, "4. المحيط", "الحرارة والنظافة", "#f472b6"),
        (560, 195, 480, 328, "5. الطريقة", "الإجراء والتعليمات", "#38bdf8"),
    ]
    for idx, (x1, y1, x2, y2, title, cause, col) in enumerate(branches):
      bp = max(0.0, min(1.0, (p - 0.25 - idx * 0.12) / 0.25))
      if bp > 0:
        cx = x1 + (x2 - x1) * bp
        cy = y1 + (y2 - y1) * bp
        c.create_line(x1, y1, cx, cy, fill=col, width=3)
        if bp > 0.7:
          offset = -14 if y2 < 195 else 14
          c.create_text(
              x2, y2 + offset, text=title, fill=col, font=("Segoe UI", 10, "bold")
          )
          c.create_text(
              (x1 + x2) / 2 - 55,
              (y1 + y2) / 2,
              text=f"- {cause}",
              fill="#cbd5e1",
              font=("Segoe UI", 9),
          )

  def draw_pareto(self, p):
    c = self.canvas
    data = [
        ("خدوش الطلاء", 45, 45),
        ("ضعف اللحام", 35, 80),
        ("ضجيج المحرك", 10, 90),
        ("نقص مسمار", 6, 96),
        ("أسباب أخرى", 4, 100),
    ]
    c.create_line(120, 320, 905, 320, fill="#64748b", width=2)
    c.create_line(120, 50, 120, 320, fill="#64748b", width=2)

    pts = []
    for i, (label, val, cum) in enumerate(data):
      x = 170 + i * 145
      bar_h = (val / 50.0) * 225 * min(1.0, p * 1.6)
      col = "#ef4444" if cum <= 80 else "#3b82f6"
      c.create_rectangle(x, 320 - bar_h, x + 78, 320, fill=col, outline="")
      c.create_text(
          x + 39,
          340,
          text=label,
          fill="#e2e8f0",
          font=("Segoe UI", 9, "bold"),
      )
      if p > 0.5:
        c.create_text(
            x + 39,
            320 - bar_h - 14,
            text=f"{val}%",
            fill="white",
            font=("Segoe UI", 10, "bold"),
        )
      cy = 320 - (cum / 100.0) * 235
      pts.append((x + 39, cy, cum))

    if p > 0.65:
      y80 = 320 - 0.8 * 235
      c.create_line(120, y80, 905, y80, fill="#fbbf24", dash=(5, 3), width=2)
      c.create_text(
          930, y80, text="80%", fill="#fbbf24", font=("Segoe UI", 10, "bold")
      )
      for i in range(len(pts) - 1):
        c.create_line(
            pts[i][0], pts[i][1], pts[i + 1][0], pts[i + 1][1], fill="#fbbf24", width=3
        )
      for px, py, cum in pts:
        c.create_oval(px - 5, py - 5, px + 5, py + 5, fill="#fbbf24", outline="")

  def draw_5why(self, p):
    c = self.canvas
    steps = [
        ("1. لماذا لم تعمل السيارة؟", "لأن البطارية فارغة من الشحن."),
        ("2. لماذا فرغت البطارية؟", "لأن المولد الكهربائي لم يشحنها."),
        ("3. لماذا لم يشحن المولد؟", "لأن حزام المولد مقطوع."),
        ("4. لماذا انقطع الحزام؟", "لأن الحزام لم يُستبدل في موعده المحدد."),
        (
            "5. لماذا لم يُستبدل في موعده؟ (السبب الجذري)",
            "لأن جدول الصيانة الوقائية لم يُتَّبع بدقة.",
        ),
    ]
    for i, (q, ans) in enumerate(steps):
      sp = max(0.0, min(1.0, (p - i * 0.16) / 0.25))
      if sp > 0:
        y = 22 + i * 70
        bg = "#7f1d1d" if i == 4 else "#1e293b"
        border = "#ef4444" if i == 4 else "#38bdf8"
        c.create_rectangle(
            105, y, 915, y + 52, fill=bg, outline=border, width=2
        )
        c.create_text(
            895,
            y + 16,
            text=q,
            anchor="e",
            fill=border,
            font=("Segoe UI", 10, "bold"),
        )
        c.create_text(
            895, y + 36, text=ans, anchor="e", fill="white", font=("Segoe UI", 10)
        )

  def draw_pdca(self, p):
    c = self.canvas
    cx, cy, r = 510, 195, 130
    quads = [
        (90, 90, "#3b82f6", "P - خطط\n(تحديد الهدف والخطة)", 380, 125),
        (0, 90, "#10b981", "D - نفّذ\n(تطبيق الخطة عملياً)", 640, 125),
        (270, 90, "#f59e0b", "C - تحقق\n(قياس ومراجعة النتائج)", 640, 265),
        (180, 90, "#ef4444", "A - تصرّف\n(تعميم الحل وتصحيح المسار)", 380, 265),
    ]
    for idx, (start, extent, col, label, tx, ty) in enumerate(quads):
      if p > idx * 0.2:
        c.create_arc(
            cx - r,
            cy - r,
            cx + r,
            cy + r,
            start=start,
            extent=extent - 4,
            fill=col,
            outline="#0b1120",
            width=4,
        )
        c.create_text(
            tx, ty, text=label, fill="white", font=("Segoe UI", 10, "bold")
        )

    c.create_oval(
        cx - 58, cy - 58, cx + 58, cy + 58, fill="#0f172a", outline="white", width=3
    )
    c.create_text(
        cx,
        cy,
        text="تحسين\nمستمر",
        fill="#38bdf8",
        font=("Segoe UI", 10, "bold"),
    )


if __name__ == "__main__":
  root = tk.Tk()
  app = QualiFushaApp(root)
  root.mainloop()