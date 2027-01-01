# 🎓 Campus Truth or Dare

A truth or dare party game about university life, played in the Windows terminal. Pass one laptop around, spin for a player and let the group judge.

## Features

- 300 cards: 50 truths and 50 dares for each of three spice levels
- 🙂 Chill, 🌶 Spicy and 🔥 Savage modes
- Animated, fair player spinner with sound
- No repeated cards until a pile runs out
- Scoreboard, final leaderboard and awards

## Download and play

Requires Windows. Windows 11 with Windows Terminal is recommended. Python is not needed.

1. Download `CampusTruthOrDare.exe`.
2. Double-click it.

The app is unsigned, so Windows SmartScreen may show a warning. If you trust the download, click **More info**, then **Run anyway**.

## How to play

1. Choose **New game**.
2. Enter at least two names, then press Enter on a blank line.
3. Pick a spice level.
4. When the spinner picks you, choose **Truth** or **Dare**.
5. The group decides whether you did it or chickened out.
6. Choose **Next spin**, **Scoreboard** or **End game**.

Use the arrow keys and Enter to choose. Pressing Ctrl+C during a turn also ends the game and shows the results.

| Result | Points |
| --- | --- |
| Truth completed | +1 |
| Dare completed | +2 |
| Chickened out | -1 |

**Play nice:** anyone can pass on a card that makes them uncomfortable or isn't safe to do.

## Run from source

You need Python 3. In PowerShell, from the project folder:

```powershell
py -m venv .venv
.venv\Scripts\python -m pip install rich questionary
.venv\Scripts\python main.py
```

## Build the executable

```powershell
.venv\Scripts\python -m pip install pyinstaller
.venv\Scripts\python -m PyInstaller --clean --onefile --name CampusTruthOrDare --add-data "truths-and-dares.json;." --collect-submodules rich main.py
```

The result is `dist\CampusTruthOrDare.exe`.

## Project structure

| File | Purpose |
| --- | --- |
| `main.py` | Settings and entry point |
| `game.py` | Game logic and screens |
| `deck.py` | Loading and dealing cards |
| `truths-and-dares.json` | All truths and dares |

## Add your own cards

Open `truths-and-dares.json` and add a line to the level and type you want. Keep the commas and quotation marks valid. Rebuild the executable afterwards, because the cards are packed inside it.