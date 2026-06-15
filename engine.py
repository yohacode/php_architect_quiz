import json
import random
from pathlib import Path
import importlib.util
import re

from levels.helper.functions import ensure_progress, xp as safe_xp

# Optional color support
try:
    from colorama import Fore, Style, init as _init_colorama

    _init_colorama(autoreset=True)

    COLORS = {
        "green": Fore.GREEN,
        "red": Fore.RED,
        "cyan": Fore.CYAN,
        "yellow": Fore.YELLOW,
        "reset": Style.RESET_ALL,
    }
except Exception:
    # Fallback to ANSI sequences; Windows may not show them without colorama
    COLORS = {
        "green": "\033[32m",
        "red": "\033[31m",
        "cyan": "\033[36m",
        "yellow": "\033[33m",
        "reset": "\033[0m",
    }


def color_text(text: str, color: str) -> str:
    code = COLORS.get(color, "")
    reset = COLORS.get("reset", "")
    return f"{code}{text}{reset}"

PROGRESS_FILE = "progress.json"
LEVELS_DIR = Path(__file__).parent / "levels"


def _load_level_module(path: Path):
    spec = importlib.util.spec_from_file_location(path.stem, str(path))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return getattr(mod, "LEVEL_DATA", None)


def load_levels():
    """Load all level modules from the `levels/` directory.

    Returns a dict keyed by integer level number.
    """
    levels = {}

    if not LEVELS_DIR.exists():
        return levels

    for p in sorted(LEVELS_DIR.iterdir()):
        if p.suffix != ".py":
            continue

        m = re.match(r"level(\d+)_", p.name)
        if not m:
            continue

        idx = int(m.group(1))
        data = _load_level_module(p)
        if data:
            levels[idx] = data

    return levels


def load_progress():
    path = Path(PROGRESS_FILE)

    if not path.exists():
        return ensure_progress({"xp": 0, "level_unlocked": 1, "answers": []})

    data = json.loads(path.read_text())
    if "answers" not in data:
        data["answers"] = []
    data = ensure_progress(data)
    data.setdefault("level_unlocked", 1)
    data["xp"] = safe_xp(data["xp"])
    return data


def save_progress(progress):
    progress = ensure_progress(progress)
    progress["xp"] = safe_xp(progress["xp"])
    Path(PROGRESS_FILE).write_text(json.dumps(progress, indent=2))


def rank(xp: int) -> str:
    if xp < 100:
        return "Junior"

    if xp < 250:
        return "Mid-Level"

    if xp < 500:
        return "Senior"

    if xp < 750:
        return "Lead"

    return "Architect"


def ask(question):
    """Ask a question and return a tuple (is_correct: bool, selected_index: int)."""
    print("\n" + "=" * 60)
    print(color_text(question["question"], "cyan"))
    print()

    choices = question.get("choices", [])
    for idx, choice in enumerate(choices, start=1):
        print(f"{idx}. {choice}")

    # Loop until valid numeric input provided
    while True:
        answer = input("\nAnswer (enter the choice number): ").strip()

        if not answer:
            print(color_text("Please enter a choice number.", "yellow"))
            continue

        if not answer.isdigit():
            print(color_text("Invalid input — please enter a number.", "yellow"))
            continue

        idx = int(answer)
        if idx < 1 or idx > len(choices):
            print(color_text(f"Please enter a number between 1 and {len(choices)}.", "yellow"))
            continue

        is_correct = idx == question["answer"]
        return is_correct, idx


def play_level(level_data, level_index=None):
    """Play a level and return (earned_xp:int, records:list).

    Each record is a dict with keys: level, question, selected, selected_text,
    correct_answer, correct (bool), xp
    """
    earned = 0
    records = []

    questions = level_data.get("questions", [])[:]
    random.shuffle(questions)

    for q in questions:
        is_correct, selected = ask(q)

        if is_correct:
            print(color_text("✅ Correct", "green"))
            earned += q.get("xp", 0)
        else:
            print(color_text("❌ Wrong", "red"))

        rec = {
            "level": level_index,
            "level_name": level_data.get("name"),
            "question": q.get("question"),
            "selected": selected,
            "selected_text": q.get("choices", [])[selected - 1] if q.get("choices") else None,
            "correct_answer": q.get("answer"),
            "correct_answer_text": q.get("choices", [])[q.get("answer") - 1] if q.get("choices") else None,
            "correct": is_correct,
            "xp": q.get("xp", 0),
        }

        records.append(rec)

    return earned, records
