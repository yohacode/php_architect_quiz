import tkinter as tk
from tkinter import messagebox, scrolledtext

from engine import load_levels, load_progress, save_progress, rank


class QuizApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("PHP Architect Challenge")
        self.geometry("820x560")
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
        self.create_widgets()
        self.show_main_menu()

    def create_widgets(self):
        header_frame = tk.Frame(self, padx=12, pady=8)
        header_frame.pack(fill="x")

        self.xp_label = tk.Label(header_frame, text="XP: 0", font=("Segoe UI", 14, "bold"))
        self.xp_label.pack(side="left")

        self.rank_label = tk.Label(header_frame, text="Rank: Junior", font=("Segoe UI", 14, "bold"))
        self.rank_label.pack(side="right")

        main_frame = tk.Frame(self, padx=12, pady=8)
        main_frame.pack(fill="both", expand=True)

        left_frame = tk.LabelFrame(main_frame, text="Menu", padx=10, pady=10)
        left_frame.pack(side="left", fill="y")

        tk.Label(left_frame, text="Unlocked Levels:", font=("Segoe UI", 11, "bold")).pack(anchor="w")
        self.level_listbox = tk.Listbox(left_frame, width=24, height=18, activestyle="none")
        self.level_listbox.pack(pady=6)

        tk.Button(left_frame, text="Start Level", width=22, command=self.start_selected_level).pack(pady=4)
        tk.Button(left_frame, text="View Answer History", width=22, command=self.show_history).pack(pady=4)
        tk.Button(left_frame, text="View All Questions", width=22, command=self.show_all_questions).pack(pady=4)
        tk.Button(left_frame, text="Refresh Status", width=22, command=self.show_main_menu).pack(pady=4)
        tk.Button(left_frame, text="Quit", width=22, command=self.destroy).pack(pady=12)

        right_frame = tk.LabelFrame(main_frame, text="Quiz Content", padx=10, pady=10)
        right_frame.pack(side="left", fill="both", expand=True, padx=(10, 0))

        self.content_frame = tk.Frame(right_frame)
        self.content_frame.pack(fill="both", expand=True)

    def refresh_status(self):
        self.xp_label.config(text=f"XP: {self.progress['xp']}")
        self.rank_label.config(text=f"Rank: {rank(self.progress['xp'])}")

    def clear_content(self):
        for widget in self.content_frame.winfo_children():
            widget.destroy()
        self.selected_answer.set(0)
        self.current_question_answered = False

    def show_main_menu(self):
        self.refresh_status()
        self.level_listbox.delete(0, tk.END)
        self.unlocked_levels = []

        for level in sorted(self.levels):
            if level <= self.progress["level_unlocked"]:
                self.unlocked_levels.append(level)
                self.level_listbox.insert(tk.END, f"{level}: {self.levels[level]['name']}")

        self.clear_content()
        welcome = tk.Label(
            self.content_frame,
            text="Welcome to the PHP Architect Challenge!\nSelect a level from the left to begin, or view your history.",
            font=("Segoe UI", 13),
            justify="left",
            wraplength=520,
        )
        welcome.pack(anchor="nw", padx=8, pady=8)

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
        self.question_label = tk.Label(
            self.content_frame,
            text=f"Q{self.current_question_index + 1}: {question['question']}",
            font=("Segoe UI", 12, "bold"),
            wraplength=520,
            justify="left",
        )
        self.question_label.pack(anchor="nw", pady=(0, 10), padx=8)

        self.choices_frame = tk.Frame(self.content_frame)
        self.choices_frame.pack(anchor="nw", padx=8)

        for idx, choice in enumerate(question.get("choices", []), start=1):
            radio = tk.Radiobutton(
                self.choices_frame,
                text=choice,
                variable=self.selected_answer,
                value=idx,
                font=("Segoe UI", 11),
                anchor="w",
                justify="left",
                wraplength=500,
            )
            radio.pack(fill="x", pady=2)

        self.feedback_label = tk.Label(self.content_frame, text="", font=("Segoe UI", 11), fg="blue", wraplength=520, justify="left")
        self.feedback_label.pack(anchor="nw", pady=(10, 5), padx=8)

        self.submit_button = tk.Button(self.content_frame, text="Submit Answer", width=18, command=self.on_submit_answer)
        self.submit_button.pack(anchor="nw", padx=8, pady=8)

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
                self.feedback_label.config(text=f"✅ Correct! You earned {question.get('xp', 0)} XP.", fg="green")
            else:
                self.feedback_label.config(text=f"❌ Wrong. Correct answer: {correct_text}", fg="red")

            self.current_question_answered = True
            self.submit_button.config(text="Next Question")
            for child in self.choices_frame.winfo_children():
                child.config(state="disabled")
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
        summary_text = (
            f"Level {self.current_level} complete!\n\n"
            f"Questions answered: {len(self.current_records)}\n"
            f"XP earned this level: {earned}\n"
            f"Total XP: {self.progress['xp']}\n"
            f"Rank: {rank(self.progress['xp'])}\n"
        )
        summary_label = tk.Label(self.content_frame, text=summary_text, font=("Segoe UI", 12), justify="left", wraplength=520)
        summary_label.pack(anchor="nw", padx=8, pady=8)

        tk.Button(self.content_frame, text="Back to Menu", width=16, command=self.show_main_menu).pack(anchor="nw", padx=8, pady=10)

    def show_history(self):
        self.clear_content()
        answers = self.progress.get("answers", [])
        if not answers:
            no_label = tk.Label(self.content_frame, text="No answers recorded yet.", font=("Segoe UI", 12, "italic"), fg="orange")
            no_label.pack(anchor="nw", padx=8, pady=8)
            return

        text = scrolledtext.ScrolledText(self.content_frame, wrap=tk.WORD, state="normal", width=70, height=25)
        for i, a in enumerate(answers, start=1):
            status = "Correct" if a.get("correct") else "Wrong"
            text.insert(tk.END, f"{i}. Level {a.get('level')} - {a.get('level_name')} ({status})\n")
            text.insert(tk.END, f"   Q: {a.get('question')}\n")
            text.insert(tk.END, f"   Your answer: {a.get('selected_text')} ({a.get('selected')})\n")
            text.insert(tk.END, f"   Correct answer: {a.get('correct_answer_text')} ({a.get('correct_answer')})\n\n")
        text.configure(state="disabled")
        text.pack(fill="both", expand=True)

    def show_all_questions(self):
        self.clear_content()
        answers = self.progress.get("answers", [])
        answered_map = {(a["level"], a["question"]): a for a in answers}

        text = scrolledtext.ScrolledText(self.content_frame, wrap=tk.WORD, state="normal", width=70, height=25)
        for level in sorted(self.levels):
            text.insert(tk.END, f"Level {level}: {self.levels[level]['name']}\n")
            for idx, question in enumerate(self.levels[level].get("questions", []), start=1):
                key = (level, question.get("question"))
                record = answered_map.get(key)
                if record:
                    text.insert(tk.END, f"  {idx}. {question.get('question')} (Answered)\n")
                    text.insert(tk.END, f"       Your answer: {record.get('selected_text')} ({record.get('selected')})\n")
                    text.insert(tk.END, f"       Correct answer: {record.get('correct_answer_text')} ({record.get('correct_answer')})\n")
                    text.insert(tk.END, f"       Result: {'Correct' if record.get('correct') else 'Wrong'}\n")
                else:
                    text.insert(tk.END, f"  {idx}. {question.get('question')} (Not answered)\n")
                text.insert(tk.END, "\n")
            text.insert(tk.END, "\n")
        text.configure(state="disabled")
        text.pack(fill="both", expand=True)


if __name__ == "__main__":
    app = QuizApp()
    app.mainloop()
