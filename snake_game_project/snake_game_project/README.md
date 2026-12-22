# Snake Game - Neon Arcade Edition

[![Python syntax check](https://github.com/AbubakerAfzal01/snake-game-project/actions/workflows/python-check.yml/badge.svg)](https://github.com/AbubakerAfzal01/snake-game-project/actions/workflows/python-check.yml)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A polished grid-based Snake game built with Python and Pygame. Collect
apples, grow the snake, avoid collisions, and customize the appearance and
audio from the in-game settings menu.

**Institution:** The Islamia University of Bahawalpur  
**Developer:** Abu Baker Afzal

## Features

- Classic Snake gameplay with apple collection and snake growth
- Wall and self-collision detection
- Live score and session-best score
- Five snake color themes: Mint, Cyan, Purple, Pink, and Gold
- Background music and sound effects with one-click controls
- Resizable Pygame window with a minimum size of 720 x 520
- Animated apple, neon styling, and game-over screen
- Standalone Windows executable

> Settings and the best score reset when the application closes.

## Download and Play

The repository includes a pre-built Windows executable:

1. Download or clone this repository.
2. Open `SnakeGame.exe`.
3. Start playing. Python does not need to be installed.

On Windows Security, SmartScreen, or antivirus software may ask for
confirmation before running a downloaded executable.

## Run from Source

### Requirements

- Python 3.8 or newer
- Pygame

### Windows

```powershell
git clone https://github.com/AbubakerAfzal01/snake-game-project.git
cd snake-game-project
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

### macOS and Linux

```bash
git clone https://github.com/AbubakerAfzal01/snake-game-project.git
cd snake-game-project
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

## Controls

| Input | Action |
| --- | --- |
| Arrow keys | Move the snake |
| `S` or gear button | Open settings |
| Color buttons | Change the snake theme |
| Sound button | Toggle music and sound effects |
| `Esc` or `S` | Close settings |
| Enter | Start a new run after game over |
| `Esc` outside settings | Quit |

After closing settings, gameplay resumes after a short three-second countdown.

## Project Structure

```text
snake-game-project/
|-- main.py                 Pygame application source
|-- requirements.txt        Python dependencies
|-- resources/              Music and sound effects
|-- SnakeGame.exe           Pre-built Windows executable
|-- README.md               Project documentation
|-- LICENSE                 MIT license
|-- .gitignore              Generated-file exclusions
`-- .github/workflows/      GitHub Actions syntax check
```

## Build a Windows Executable

Create the executable in a Windows virtual environment:

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller
.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --onefile --windowed --name SnakeGame --add-data "resources;resources" --distpath dist main.py
```

The generated executable will be available at `dist\SnakeGame.exe`.

## Troubleshooting

### Pygame is missing

Activate the virtual environment and run:

```text
python -m pip install -r requirements.txt
```

### Audio does not play

The game can continue without audio if Pygame cannot initialize the system
mixer or load a file. Check the system audio device and verify that all files
inside `resources/` are present.

### Resource files cannot be found

Run `main.py` from the repository folder, or keep the `resources/` folder next
to the source file. For an executable build, include `resources` with PyInstaller
using the `--add-data` command shown above.

## Attribution and License

This project is adapted from a Codebasics Pygame Snake tutorial. Original
tutorial and media source URLs are not recorded in the repository.

This project is distributed under the [MIT License](LICENSE).
