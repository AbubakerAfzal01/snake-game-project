# 🐍 Snake Game — Neon Arcade Edition

<p align="center">
  A classic Snake game with neon visuals, built with Python and Pygame.
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.8%2B-3776AB?logo=python&logoColor=white" alt="Python 3.8+">
  <img src="https://img.shields.io/badge/Pygame-Game%20Development-00BFA5" alt="Pygame">
  <a href="https://github.com/AbubakerAfzal01/snake-game-project/actions/workflows/python-check.yml">
   
  </a>
  <a href="LICENSE">
    <img src="https://img.shields.io/badge/License-MIT-yellow.svg" alt="MIT License">
  </a>
</p>

---



### 🎬 Demo Video



https://github.com/user-attachments/assets/d590fc0e-65e9-4143-bc06-f918f28c89e9



---

## ✨ Features

- **Classic gameplay** — Collect apples and grow the snake.
- **Collision detection** — Avoid walls and the snake's own body.
- **Live scoring** — Track your current score and session best.
- **Custom themes** — Choose from five snake color themes.
- **Audio controls** — Toggle background music and sound effects.
- **Resizable window** — Minimum size of 720 × 520 pixels.
- **Neon visuals** — Animated apples and a neon-styled game board.
- **Game-over screen** — Restart the game after a collision.
- **Standalone executable** — Play on Windows without installing Python.

### 🎨 Snake Color Themes

| Theme | Color |
| --- | --- |
| Mint | 🟢 |
| Cyan | 🔵 |
| Purple | 🟣 |
| Pink | 🩷 |
| Gold | 🟡 |

> Settings and the session-best score reset when the application closes.

---

## 📥 Download and Play

1. Open the [GitHub repository](https://github.com/AbubakerAfzal01/snake-game-project).
2. Select **Code → Download ZIP**.
3. Extract the downloaded ZIP file.
4. Open `SnakeGame.exe`.

Python and Pygame are not required to run the standalone Windows executable.

> **Windows users:** SmartScreen or antivirus software may display a warning for an unfamiliar executable. Verify its source before running it.

---

## 🚀 Run from Source

### Requirements

- Python 3.8 or newer
- Pygame
- Git (for cloning the repository)

### Windows

Run the following commands in PowerShell:

```powershell
git clone https://github.com/AbubakerAfzal01/snake-game-project.git
cd snake-game-project

py -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

### macOS and Linux

Run the following commands in your terminal:

```bash
git clone https://github.com/AbubakerAfzal01/snake-game-project.git
cd snake-game-project

python3 -m venv .venv
source .venv/bin/activate

python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

---

## ⌨️ Game Controls

| Input | Action |
| --- | --- |
| Arrow keys | Move the snake |
| `S` or gear button | Open settings |
| Color buttons | Change the snake theme |
| Sound button | Toggle music and sound effects |
| `Esc` or `S` | Close settings |
| `Enter` | Start a new run after game over |
| `Esc` outside settings | Quit the game |

After closing settings, gameplay resumes following a three-second countdown.

---

## 📂 Project Structure

```text
snake-game-project/
├── main.py
├── requirements.txt
├── resources/
├── SnakeGame.exe
├── docs/
│   └── images/
│       └── gameplay.webp
├── .github/
│   └── workflows/
│       └── python-check.yml
├── .gitignore
├── LICENSE
└── README.md
```

| File / Folder | Purpose |
| --- | --- |
| `main.py` | Main Pygame application |
| `requirements.txt` | Python dependencies |
| `resources/` | Background music and sound effects |
| `SnakeGame.exe` | Standalone Windows executable |
| `docs/images/` | Gameplay screenshot |
| `.github/workflows/` | Automated Python syntax check |
| `LICENSE` | MIT license |

---

## 📦 Build a Windows Executable

To build your own standalone executable, run these commands in PowerShell from the project directory:

```powershell
.\.venv\Scripts\python.exe -m pip install pyinstaller

.\.venv\Scripts\python.exe -m PyInstaller --noconfirm --onefile --windowed --name SnakeGame --add-data "resources;resources" --distpath dist main.py
```

The generated executable will be available at `dist\SnakeGame.exe`.

---

## 🛠️ Troubleshooting

### Pygame is missing

Install the project dependencies:

```bash
python -m pip install -r requirements.txt
```

### Audio does not play

- Check your system audio output.
- Verify that the audio files are present in `resources/`.
- Check that sound is enabled in the settings menu.

The game can continue without audio if Pygame cannot initialize the system mixer or load an audio file.

### Resource files cannot be found

Run `main.py` from the repository's root directory and ensure that the `resources/` folder is present.

For executable builds, include the resources using the `--add-data` option shown above.

---

##  Credits

- Adapted from the Codebasics Pygame Snake tutorial. The neon UI, settings panel, colour themes, wall collision, speed and bug fixes are my own additions.
- AI coding assistance was used while developing and checking some changes.

---

## 📄 License

This project is distributed under the [MIT License](LICENSE).

---

**Developed by Abu Baker Afzal**  
The Islamia University of Bahawalpur
