# PHP Architect Challenge

A desktop quiz app built with Python and Tkinter that tests PHP architecture knowledge through progressive challenge levels.

## Features

- Modern Tkinter GUI with animated cards, progress tracking, and level management
- Ten quiz levels covering PHP architecture topics like interfaces, dependency injection, SOLID, frameworks, containers, and more
- XP-based ranking system from Junior to Architect
- Persistent progress stored in `progress.json`
- Optional console quiz engine that can load and play levels programmatically

## Project Structure

- `main.py` - Launches the Tkinter GUI
- `gui_main.py` - Main application class and UI implementation
- `engine.py` - Core quiz engine, level loading, progress management, and console play functionality
- `progress.json` - Saved progress and answer history
- `levels/` - Quiz level definitions
- `requirements.txt` - Python dependency list
- `main.spec` - PyInstaller spec for building a standalone executable

## Requirements

- Python 3.8+
- `tkinter` (usually included with Python installations)
- `colorama` for optional console color output

## Installation

1. Clone or download the repository
2. Create and activate a virtual environment

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

3. Install dependencies

```powershell
pip install -r requirements.txt
```

## Running the App

Start the GUI from the repository root:

```powershell
python main.py
```

The app opens a window with a control panel, unlocked levels list, progress display, and quiz content.

## Building a Standalone Executable

A PyInstaller spec file is included for building a single-file executable.

```powershell
.\.venv\Scripts\python.exe -m PyInstaller --onefile --windowed --add-data "levels;levels" --add-data "progress.json;." main.py
```

The built executable will appear in the `dist/` folder.

## Progress and Save Data

Progress is stored in `progress.json` and includes:

- `xp` - total experience
- `level_unlocked` - highest unlocked level
- `answers` - answer history with selected choices and correctness

If `progress.json` is missing, the app creates default progress data.

## Extending the Quiz

To add or update questions:

1. Edit or add a `levelX_*.py` file in `levels/`
2. Update the `LEVEL_DATA` structure with questions, choices, answers, and XP values
3. Restart the app

## Notes

- The GUI binds `Enter` to submit answers and `F11` to toggle fullscreen.
- The console engine in `engine.py` can also be used for headless quiz play.

## License

This project is provided as-is. Modify and use it freely for learning or testing purposes.
