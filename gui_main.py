import math
import tkinter as tk
import tkinter.font as tkfont
from tkinter import messagebox, scrolledtext, ttk

from engine import load_levels, load_progress, save_progress, rank


BG = "#080b16"
PANEL = "#111827"
CARD = "#151d2e"
ACCENT = "#5eead4"
ACCENT_DARK = "#14b8a6"
TEXT = "#e2e8f0"
SUBTEXT = "#94a3b8"
BUTTON = "#111827"
BORDER = "#172a45"


class ModernButton(ttk.Button):
    def __init__(self, master=None, **kwargs):
        super().__init__(master, style="Accent.TButton", **kwargs)
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)

    def on_enter(self, event):
        self.state(["active"])

    def on_leave(self, event):
        self.state(["!active"])


class QuizApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PHP Architect Challenge")
        self.geometry("900x620")
        self.configure(bg=BG)
        self.resizable(False, False)

        self.levels = load_levels()
        self.progress = load_progress()
        self.current_level = None
        self.current_questions = []
        self.current_question_index = 0
        self.current_records = []
        self.current_question_answered = False
        self.selected_answer = tk.IntVar(value=0)
        self.unlocked_levels = []

        self.style = ttk.Style(self)
        self.style.theme_use("clam")

        self.primary_font = tkfont.Font(family="Segoe UI", size=10)
        self.heading_font = tkfont.Font(family="Segoe UI Semibold", size=16)
        self.title_font = tkfont.Font(family="Segoe UI Semibold", size=14)
        self.body_font = tkfont.Font(family="Segoe UI", size=11)
        self.body_bold = tkfont.Font(family="Segoe UI", size=11, weight="bold")
        self.button_font = tkfont.Font(family="Segoe UI", size=10, weight="bold")
        self.mono_font = tkfont.Font(family="Consolas", size=10)

        self.is_fullscreen = False
        self.glow_phase = 0

        self.option_add("*Font", self.primary_font)
        self.style.configure("TFrame", background=BG)
        self.style.configure("Accent.TButton", background=ACCENT, foreground=BG, font=self.button_font, borderwidth=0, focusthickness=0, padding=(12, 10), relief="flat")
        self.style.map("Accent.TButton", background=[("active", ACCENT_DARK), ("pressed", "#22c55e")])
        self.style.configure("Dark.TFrame", background=BG)
        self.style.configure("Panel.TFrame", background=PANEL, borderwidth=0, relief="flat")
        self.style.configure("Card.TFrame", background=CARD, borderwidth=0, relief="flat")
        self.style.configure("Separator.TSeparator", background=BORDER)
        self.style.configure("Header.TLabel", background=BG, foreground=TEXT, font=self.heading_font)
        self.style.configure("Sub.TLabel", background=BG, foreground=SUBTEXT, font=self.body_font)
        self.style.configure("CardTitle.TLabel", background=CARD, foreground=TEXT, font=self.title_font)
        self.style.configure("CardText.TLabel", background=CARD, foreground=SUBTEXT, font=self.body_font)
        self.style.configure("CardHeader.TLabel", background=CARD, foreground=ACCENT, font=tkfont.Font(family="Segoe UI Semibold", size=12))
        self.style.configure("CardDescription.TLabel", background=CARD, foreground=SUBTEXT, font=tkfont.Font(family="Segoe UI", size=10))
        self.style.configure("Metric.TLabel", background=CARD, foreground=TEXT, font=self.title_font)
        self.style.configure("MetricValue.TLabel", background=CARD, foreground=ACCENT, font=self.heading_font)
        self.style.configure("PanelHeader.TLabel", background=PANEL, foreground=TEXT, font=self.title_font)
        self.style.configure("Accent.Horizontal.TProgressbar", troughcolor=PANEL, background=ACCENT, bordercolor=BORDER, lightcolor=ACCENT, darkcolor=ACCENT_DARK)
        self.style.configure("AnimatedCard.TFrame", background=CARD, borderwidth=0, relief="flat")

        self.create_icons()
        self.create_widgets()
        self.start_card_glow()
        self.bind("<F11>", lambda event: self.toggle_fullscreen())
        self.bind("<Escape>", lambda event: self.exit_fullscreen())
        # Allow pressing Enter to submit the current answer
        self.bind("<Return>", lambda event: self.on_submit_answer())
        self.show_main_menu(animated=False)

    def create_widgets(self):
        top_frame = ttk.Frame(self, style="Dark.TFrame", padding=(26, 18, 26, 12))
        top_frame.pack(fill="x")

        logo = tk.Label(top_frame, image=self.banner_icon, bg=BG)
        logo.pack(side="left", padx=(0, 12))
        title = ttk.Label(top_frame, text="PHP Architect Challenge", style="Header.TLabel")
        title.pack(side="left")

        self.status_frame = ttk.Frame(top_frame, style="Dark.TFrame")
        self.status_frame.pack(side="right")

        self.xp_label = ttk.Label(self.status_frame, text="XP: 0", style="Sub.TLabel")
        self.xp_label.pack(anchor="e")
        self.rank_label = ttk.Label(self.status_frame, text="Rank: Junior", style="Sub.TLabel")
        self.rank_label.pack(anchor="e")

        sep = ttk.Separator(self, style="Separator.TSeparator", orient="horizontal")
        sep.pack(fill="x", padx=20, pady=(0, 4))

        body_frame = ttk.Frame(self, style="Dark.TFrame")
        body_frame.pack(fill="both", expand=True, padx=20, pady=(0, 20))

        self.panel = ttk.Frame(body_frame, style="Panel.TFrame", width=320, padding=(18, 18))
        self.panel.pack(side="left", fill="y", padx=(0, 14), pady=4)
        self.panel.pack_propagate(False)

        ttk.Label(self.panel, text="Control Center", style="PanelHeader.TLabel").pack(anchor="w", pady=(2, 8))
        ttk.Label(self.panel, text="Unlock levels, review answers, and manage your progress.", style="CardDescription.TLabel").pack(anchor="w", pady=(0, 16))
        ttk.Label(self.panel, text="Unlocked Levels", style="CardText.TLabel").pack(anchor="w", pady=(0, 10))

        self.level_listbox = tk.Listbox(
            self.panel,
            bg="#0f1724",
            fg=TEXT,
            selectbackground="#0ea5e9",
            selectforeground=BG,
            activestyle="none",
            bd=0,
            highlightthickness=0,
            font=self.body_font,
            relief="flat",
            height=10,
        )
        self.level_listbox.pack(fill="both", expand=True, padx=0, pady=(0, 14))

        self.action_buttons = []
        for label, command in [
            ("Start Level", self.start_selected_level),
            ("View Answer History", self.show_history),
            ("View All Questions", self.show_all_questions),
            ("Refresh Status", self.show_main_menu),
        ]:
            btn = ModernButton(self.panel, text=label, command=command)
            btn.pack(fill="x", padx=0, pady=6)
            self.action_buttons.append(btn)

        self.panel_status = ttk.Frame(self.panel, style="Panel.TFrame", padding=(0, 14, 0, 0))
        self.panel_status.pack(fill="x", pady=(16, 0))
        ttk.Label(self.panel_status, text="Progress", style="CardText.TLabel").pack(anchor="w", pady=(0, 6))
        self.progress_bar = ttk.Progressbar(self.panel_status, length=240, maximum=100, style="Accent.Horizontal.TProgressbar")
        self.progress_bar.pack(fill="x", pady=(0, 8))
        self.progress_label = ttk.Label(self.panel_status, text="Level 1 of 10", style="CardText.TLabel")
        self.progress_label.pack(anchor="w")

        self.fullscreen_btn = ModernButton(self.panel, text="Fullscreen", command=self.toggle_fullscreen)
        self.fullscreen_btn.pack(fill="x", padx=0, pady=(12, 0))
        self.exit_btn = ModernButton(self.panel, text="Exit Fullscreen", command=self.exit_fullscreen)
        self.exit_btn.pack(fill="x", padx=0, pady=(8, 0))

        self.content_holder = ttk.Frame(body_frame, style="Dark.TFrame", padding=(0, 0, 0, 0))
        self.content_holder.pack(side="left", fill="both", expand=True)
        self.content_card = ttk.Frame(self.content_holder, style="AnimatedCard.TFrame", padding=(26, 20))
        self.content_card.place(relx=1.0, rely=0.0, relwidth=1.0, relheight=1.0)

    def refresh_status(self):
        self.xp_label.config(text=f"XP: {self.progress['xp']}")
        self.rank_label.config(text=f"Rank: {rank(self.progress['xp'])}")
        total_levels = len(self.levels)
        current_level = min(self.progress["level_unlocked"], total_levels)
        progress_percent = int((current_level / total_levels) * 100)
        self.progress_bar.config(value=progress_percent)
        self.progress_label.config(text=f"Level {current_level} of {total_levels}")

    def toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        self.attributes("-fullscreen", self.is_fullscreen)
        self.fullscreen_btn.config(text="Exit Fullscreen" if self.is_fullscreen else "Fullscreen")

    def exit_fullscreen(self):
        if self.is_fullscreen:
            self.is_fullscreen = False
            self.attributes("-fullscreen", False)
            self.fullscreen_btn.config(text="Fullscreen")

    def create_icons(self):
        self.banner_icon = tk.PhotoImage(width=24, height=24)
        for x in range(24):
            for y in range(24):
                if (x - 12) ** 2 + (y - 12) ** 2 < 95:
                    color = ACCENT if (x + y) % 2 == 0 else ACCENT_DARK
                    self.banner_icon.put(color, (x, y))

        self.correct_icon = tk.PhotoImage(width=16, height=16)
        for x in range(16):
            for y in range(16):
                if (x - 8) ** 2 + (y - 8) ** 2 < 64:
                    self.correct_icon.put("#4ade80", (x, y))

        self.wrong_icon = tk.PhotoImage(width=16, height=16)
        for x in range(16):
            for y in range(16):
                if (x - 8) ** 2 + (y - 8) ** 2 < 64:
                    self.wrong_icon.put("#f87171", (x, y))

        self.icon_refs = [self.banner_icon, self.correct_icon, self.wrong_icon]

    def start_card_glow(self):
        # slower, smoother glow
        self.glow_phase += 0.06
        offset = int((1 + math.sin(self.glow_phase)) * 8)
        shade = 27 + offset
        animated_color = f"#15{shade:02x}{shade:02x}"
        self.style.configure("AnimatedCard.TFrame", background=animated_color)
        self.after(160, self.start_card_glow)

    def clear_content(self):
        for widget in self.content_card.winfo_children():
            widget.destroy()
        self.selected_answer.set(0)
        self.current_question_answered = False

    def create_scrollable_section(self):
        # Build a robust scrollable area using a Canvas + inner tk.Frame (tk.Frame supports bg)
        container = tk.Frame(self.content_card, bg=CARD)
        container.pack(fill="both", expand=True, padx=24, pady=(0, 20))

        canvas = tk.Canvas(container, bg=CARD, highlightthickness=0, bd=0)
        scrollbar = ttk.Scrollbar(container, orient="vertical", command=canvas.yview)
        canvas.configure(yscrollcommand=scrollbar.set)

        canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        scroll_frame = tk.Frame(canvas, bg=CARD)
        scroll_window = canvas.create_window((0, 0), window=scroll_frame, anchor="nw")

        def on_frame_configure(event):
            # update scrollregion and make inner width match canvas width
            canvas.configure(scrollregion=canvas.bbox("all"))
            canvas.itemconfig(scroll_window, width=canvas.winfo_width())

        def on_canvas_configure(event):
            canvas.itemconfig(scroll_window, width=event.width)

        def on_mousewheel(event):
            # cross-platform mouse wheel handling
            delta = 0
            if hasattr(event, 'delta'):
                delta = -1 * int(event.delta / 120)
            elif event.num == 5:
                delta = 1
            elif event.num == 4:
                delta = -1
            canvas.yview_scroll(delta, "units")

        scroll_frame.bind("<Configure>", on_frame_configure)
        canvas.bind("<Configure>", on_canvas_configure)
        # mouse wheel: bind to canvas so wheel works when pointer over scroll area
        canvas.bind_all("<MouseWheel>", on_mousewheel)
        canvas.bind_all("<Button-4>", on_mousewheel)
        canvas.bind_all("<Button-5>", on_mousewheel)

        return scroll_frame

    def slide_content(self):
        self.content_card.place_configure(relx=1.2)
        self._animate_slide()

    def _animate_slide(self):
        info = self.content_card.place_info()
        x = float(info["relx"])
        if x <= 0:
            self.content_card.place_configure(relx=0)
            return
        # smaller steps and slightly longer delay for a slower slide
        self.content_card.place_configure(relx=max(0, x - 0.04))
        self.after(18, self._animate_slide)

    def show_main_menu(self, animated=True):
        self.refresh_status()
        self.level_listbox.delete(0, tk.END)
        self.unlocked_levels = []

        for level in sorted(self.levels):
            if level <= self.progress["level_unlocked"]:
                self.unlocked_levels.append(level)
                self.level_listbox.insert(tk.END, f"{level}: {self.levels[level]['name']}")

        self.clear_content()
        header = ttk.Label(self.content_card, text="Welcome back!", style="CardTitle.TLabel")
        header.pack(anchor="nw", pady=(0, 8))

        summary = ttk.Label(
            self.content_card,
            text=(
                "Sharpen your PHP architecture knowledge with adaptive levels,\n"
                "visual progress, and a responsive study dashboard."
            ),
            style="CardText.TLabel",
            wraplength=680,
            justify="left",
        )
        summary.pack(anchor="nw", pady=(0, 18))

        stats_frame = ttk.Frame(self.content_card, style="Card.TFrame", padding=(16, 16))
        stats_frame.pack(fill="x", pady=(0, 18))
        stats_frame.configure(borderwidth=1, relief="solid")

        self._build_stat_card(stats_frame, "XP", str(self.progress["xp"]))
        self._build_stat_card(stats_frame, "Rank", rank(self.progress["xp"]))
        self._build_stat_card(stats_frame, "Unlocked", str(self.progress["level_unlocked"]))

        goal_frame = ttk.Frame(self.content_card, style="Card.TFrame", padding=(18, 18))
        goal_frame.pack(fill="x", pady=(0, 0))
        goal_frame.configure(borderwidth=1, relief="solid")
        ttk.Label(goal_frame, text="Current Goal", style="CardHeader.TLabel").pack(anchor="w")
        ttk.Label(
            goal_frame,
            text="Complete the next unlocked level to earn XP, unlock higher tiers, and track your progress over time.",
            style="CardDescription.TLabel",
            wraplength=680,
            justify="left",
        ).pack(anchor="w", pady=(8, 0))

        feature_frame = ttk.Frame(self.content_card, style="Card.TFrame", padding=(16, 16))
        feature_frame.pack(fill="x", pady=(18, 0))
        feature_frame.configure(borderwidth=1, relief="solid")
        ttk.Label(feature_frame, text="Dashboard Highlights", style="CardHeader.TLabel").pack(anchor="w")
        ttk.Label(
            feature_frame,
            text="Review your completed answers, track unlocked levels, and push your PHP architecture mastery with curated challenges.",
            style="CardDescription.TLabel",
            wraplength=680,
            justify="left",
        ).pack(anchor="w", pady=(8, 0))

        self.slide_content() if animated else self.content_card.place_configure(relx=0)

    def _build_stat_card(self, parent, title, value):
        card = ttk.Frame(parent, style="Panel.TFrame", padding=(16, 12))
        card.pack(side="left", fill="both", expand=True, padx=6)
        ttk.Label(card, text=title, style="CardText.TLabel").pack(anchor="w")
        ttk.Label(card, text=value, style="CardTitle.TLabel").pack(anchor="w", pady=(6, 0))

    def start_selected_level(self):
        selection = self.level_listbox.curselection()
        if not selection:
            messagebox.showwarning("Select Level", "Please select a level first.")
            return

        level = self.unlocked_levels[selection[0]]
        self.current_level = level
        self.current_questions = self.levels[level].get("questions", [])[:]
        self.current_question_index = 0
        self.current_records = []
        self.current_question_answered = False
        self.selected_answer.set(0)
        self.show_question()

    def show_question(self):
        self.clear_content()
        if self.current_question_index >= len(self.current_questions):
            self.finish_level()
            return

        question = self.current_questions[self.current_question_index]
        number = self.current_question_index + 1

        meta_frame = ttk.Frame(self.content_card, style="Card.TFrame", padding=(16, 14))
        meta_frame.pack(fill="x", padx=24, pady=(24, 8))
        meta_frame.configure(borderwidth=1, relief="solid")
        ttk.Label(meta_frame, text=f"LEVEL {self.current_level} · QUESTION {number}", style="CardHeader.TLabel").pack(anchor="w")
        ttk.Label(meta_frame, text=f"XP Reward: {question.get('xp', 0)}", style="CardDescription.TLabel").pack(anchor="w", pady=(6, 0))

        ttk.Label(self.content_card, text=question["question"], style="CardTitle.TLabel").pack(anchor="nw", padx=24, pady=(8, 12))
        ttk.Label(
            self.content_card,
            text=question["question"],
            style="CardText.TLabel",
            wraplength=700,
            justify="left",
        ).pack(anchor="nw", padx=24, pady=(0, 16))

        self.choices_container = ttk.Frame(self.content_card, style="Card.TFrame", padding=(16, 16))
        self.choices_container.pack(fill="x", padx=24, pady=(0, 10))

        for idx, choice in enumerate(question.get("choices", []), start=1):
            button = tk.Button(
                self.choices_container,
                text=choice,
                anchor="w",
                justify="left",
                font=self.body_font,
                bd=0,
                highlightthickness=0,
                relief="flat",
                bg=BUTTON,
                fg=TEXT,
                activebackground="#0ea5e9",
                activeforeground=BG,
                padx=16,
                pady=16,
                wraplength=700,
                command=lambda value=idx: self.select_answer(value),
            )
            button.pack(fill="x", pady=8)

        self.feedback_label = ttk.Label(self.content_card, text="", style="CardText.TLabel", wraplength=700, justify="left")
        self.feedback_label.pack(anchor="nw", padx=24, pady=(12, 8))

        self.submit_btn = ModernButton(self.content_card, text="Submit Answer", command=self.on_submit_answer)
        self.submit_btn.pack(anchor="w", pady=(24, 0))
        self.slide_content()

    def select_answer(self, value):
        self.selected_answer.set(value)
        for child in self.choices_container.winfo_children():
            if isinstance(child, tk.Button):
                child.configure(bg=BUTTON)
        selected_button = self.choices_container.winfo_children()[value - 1]
        selected_button.configure(bg="#0ea5e9")
        # Auto-submit shortly after selection to improve UX
        if not self.current_question_answered:
            # small delay gives user a chance to change selection
            self.after(220, lambda: self.on_submit_answer())

    def on_submit_answer(self):
        if not self.current_question_answered:
            selected = self.selected_answer.get()
            if selected == 0:
                messagebox.showwarning("No Answer", "Please choose an answer before submitting.")
                return

            question = self.current_questions[self.current_question_index]
            is_correct = selected == question["answer"]
            selected_text = question.get("choices", [])[selected - 1]
            correct_text = question.get("choices", [])[question["answer"] - 1]

            record = {
                "level": self.current_level,
                "level_name": self.levels[self.current_level].get("name"),
                "question": question.get("question"),
                "selected": selected,
                "selected_text": selected_text,
                "correct_answer": question.get("answer"),
                "correct_answer_text": correct_text,
                "correct": is_correct,
                "xp": question.get("xp", 0),
            }
            self.current_records.append(record)

            if is_correct:
                self.feedback_label.config(text=f"✅ Correct! You earned {question.get('xp', 0)} XP.")
            else:
                self.feedback_label.config(text=f"❌ Wrong. Correct answer: {correct_text}")

            self.current_question_answered = True
            self.submit_btn.config(text="Next Question")
            for child in self.choices_container.winfo_children():
                child.configure(state="disabled")
        else:
            self.current_question_index += 1
            self.current_question_answered = False
            self.selected_answer.set(0)
            self.show_question()

    def finish_level(self):
        earned = sum(rec["xp"] for rec in self.current_records if rec["correct"])
        if "answers" not in self.progress:
            self.progress["answers"] = []
        self.progress["answers"].extend(self.current_records)
        self.progress["xp"] += earned
        if self.current_level == self.progress["level_unlocked"] and self.current_level < max(self.levels.keys()):
            self.progress["level_unlocked"] += 1
        save_progress(self.progress)
        self.refresh_status()

        self.clear_content()
        ttk.Label(self.content_card, text="Level Complete", style="CardTitle.TLabel").pack(anchor="nw", padx=24, pady=(24, 8))
        ttk.Label(
            self.content_card,
            text=(
                f"Great work! You completed level {self.current_level}.\n\n"
                f"Questions answered: {len(self.current_records)}\n"
                f"XP earned: {earned}\n"
                f"Total XP: {self.progress['xp']}\n"
                f"Rank: {rank(self.progress['xp'])}"
            ),
            style="CardText.TLabel",
            wraplength=520,
            justify="left",
        ).pack(anchor="nw", padx=24, pady=(0, 20))

        ModernButton(self.content_card, text="Back to Menu", command=self.show_main_menu).pack(anchor="w", padx=24, pady=12)
        self.slide_content()

    def show_history(self):
        self.clear_content()
        answers = self.progress.get("answers", [])
        ttk.Label(self.content_card, text="Answer History", style="CardTitle.TLabel").pack(anchor="nw", padx=24, pady=(24, 8))

        if not answers:
            ttk.Label(self.content_card, text="No answers recorded yet.", style="CardText.TLabel").pack(anchor="nw", padx=24, pady=12)
            self.slide_content()
            return

        scroll_frame = self.create_scrollable_section()
        for i, a in enumerate(answers, start=1):
            card = ttk.Frame(scroll_frame, style="Card.TFrame", padding=(16, 14))
            card.pack(fill="x", pady=8)
            card.configure(borderwidth=1, relief="solid")

            status = "Correct" if a.get("correct") else "Wrong"
            icon = self.correct_icon if a.get("correct") else self.wrong_icon
            row = ttk.Frame(card, style="Card.TFrame")
            row.pack(fill="x")
            label = ttk.Label(row, image=icon, background=CARD)
            label.image = icon
            label.pack(side="left")
            ttk.Label(row, text=f"{i}. Level {a.get('level')} - {a.get('level_name')}", style="CardTitle.TLabel").pack(side="left", padx=10)
            ttk.Label(row, text=status, style="CardDescription.TLabel", foreground="#4ade80" if a.get("correct") else "#f87171").pack(side="right")

            ttk.Label(card, text=f"Q: {a.get('question')}", style="CardText.TLabel", wraplength=760, justify="left").pack(anchor="w", pady=(12, 4))
            ttk.Label(card, text=f"Your answer: {a.get('selected_text')} ({a.get('selected')})", style="CardText.TLabel", wraplength=760, justify="left").pack(anchor="w")
            ttk.Label(card, text=f"Correct answer: {a.get('correct_answer_text')} ({a.get('correct_answer')})", style="CardText.TLabel", wraplength=760, justify="left").pack(anchor="w", pady=(4, 0))

        self.slide_content()

    def show_all_questions(self):
        self.clear_content()
        answers = self.progress.get("answers", [])
        answered_map = {(a["level"], a["question"]): a for a in answers}

        ttk.Label(self.content_card, text="All Questions", style="CardTitle.TLabel").pack(anchor="nw", padx=24, pady=(24, 8))

        scroll_frame = self.create_scrollable_section()
        for level in sorted(self.levels):
            section = ttk.Frame(scroll_frame, style="Card.TFrame", padding=(16, 14))
            section.pack(fill="x", pady=(0, 12))
            section.configure(borderwidth=1, relief="solid")
            ttk.Label(section, text=f"Level {level}: {self.levels[level]['name']}", style="CardHeader.TLabel").pack(anchor="w")

            for idx, question in enumerate(self.levels[level].get("questions", []), start=1):
                key = (level, question.get("question"))
                record = answered_map.get(key)
                status_text = "Answered" if record else "Not answered"
                status_color = "#4ade80" if record and record.get("correct") else "#f87171" if record else SUBTEXT

                item_frame = ttk.Frame(section, style="Card.TFrame", padding=(10, 10))
                item_frame.pack(fill="x", pady=(10, 0))
                item_frame.configure(borderwidth=1, relief="ridge")

                header = ttk.Frame(item_frame, style="Card.TFrame")
                header.pack(fill="x")
                ttk.Label(header, text=f"{idx}. {question.get('question')}", style="CardText.TLabel", wraplength=720, justify="left").pack(side="left", anchor="w")
                ttk.Label(header, text=status_text, style="CardDescription.TLabel", foreground=status_color).pack(side="right", anchor="e")

                if record:
                    result_text = "Correct" if record.get("correct") else "Wrong"
                    result_color = "#4ade80" if record.get("correct") else "#f87171"
                    ttk.Label(item_frame, text=f"Your answer: {record.get('selected_text')} ({record.get('selected')})", style="CardText.TLabel", wraplength=720, justify="left").pack(anchor="w", pady=(8, 0))
                    ttk.Label(item_frame, text=f"Correct answer: {record.get('correct_answer_text')} ({record.get('correct_answer')})", style="CardText.TLabel", wraplength=720, justify="left").pack(anchor="w", pady=(4, 0))
                    ttk.Label(item_frame, text=f"Result: {result_text}", style="CardDescription.TLabel", foreground=result_color).pack(anchor="w", pady=(6, 0))

        self.slide_content()


if __name__ == "__main__":
    app = QuizApp()
    app.mainloop()
