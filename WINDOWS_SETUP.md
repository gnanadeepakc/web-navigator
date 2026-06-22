# 🪟 Web Navigator — Windows Setup Guide

This guide walks you through setting up **Web Navigator** on Windows 10/11 from scratch.

---

## ✅ Prerequisites

| Tool | Version | Download |
|------|---------|----------|
| Python | 3.11 or 3.12 (recommended) | https://www.python.org/downloads/ |
| Git | Latest | https://git-scm.com/download/win |
| UV (package manager) | Latest | https://docs.astral.sh/uv/getting-started/installation/ |
| Microsoft Edge or Chrome | Latest | Pre-installed on Windows 10/11 |

> ⚠️ During Python installation, **check "Add Python to PATH"** on the first screen.

---

## 🔧 Step-by-Step Installation

### 1. Install UV (Windows)

Open **PowerShell as Administrator** and run:

```powershell
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"
```

Close and reopen PowerShell after installation.

---

### 2. Clone / Extract the Project

If using Git:
```cmd
git clone https://github.com/CursorTouch/Web-Navigator.git
cd Web-Navigator
```

Or extract the ZIP you have and open the folder in Command Prompt:
```cmd
cd path\to\web-navigator-main
```

---

### 3. Install Python Dependencies

```cmd
uv sync
```

If `uv sync` fails, fall back to pip:
```cmd
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
pip install -r requirementsadd.txt
```

---

### 4. Install Playwright Browsers

```cmd
uv run playwright install
```

Or if using venv:
```cmd
playwright install
```

This downloads Chromium, Firefox, and Edge browser binaries automatically.

---

### 5. Install PyAudio (Windows-specific)

PyAudio requires a special Windows wheel. Run:

```cmd
pip install pipwin
pipwin install pyaudio
```

**If that fails**, download the `.whl` directly from:
https://www.lfd.uci.edu/~gohlke/pythonlibs/#pyaudio

Then install it:
```cmd
pip install PyAudio‑0.2.14‑cp312‑cp312‑win_amd64.whl
```
(adjust filename for your Python version)

---

### 6. Set Up the `.env` File

Create a file named `.env` in the project root (same folder as `main.py`):

```
GOOGLE_API_KEY="your_gemini_api_key_here"
BROWSER=edge
```

Get your Gemini API key from: https://aistudio.google.com/app/apikey

---

### 7. Train the Intent Model (Required First Run)

The NLU intent classifier must be trained before you can run the agent:

```cmd
uv run python src/nlu/train_intent.py
```

This creates the model files in `experiments/models/intent/`.

---

### 8. Run the Project

```cmd
uv run python main.py
```

---

## 🎤 Voice Input (Optional)

Voice input uses Whisper + sounddevice. On Windows you may need:

```cmd
pip install sounddevice soundfile openai-whisper
```

If you see a **PortAudio** error, install it via:
```cmd
pip install pipwin
pipwin install pyaudio
```

---

## 🛠️ Common Windows Issues & Fixes

| Error | Fix |
|-------|-----|
| `'uv' is not recognized` | Re-open terminal after UV install, or add `%USERPROFILE%\.local\bin` to PATH |
| `PyAudio install fails` | Use `pipwin install pyaudio` or download `.whl` manually |
| `playwright: browser not found` | Run `playwright install` again inside your venv |
| `GOOGLE_API_KEY not set` | Make sure `.env` file is in the project root folder |
| `Intent model not found` | Run `python src/nlu/train_intent.py` first |
| `torch not installed` | Run `pip install torch --index-url https://download.pytorch.org/whl/cpu` |
| `sounddevice PortAudio error` | Install PortAudio via `pipwin install pyaudio` |
| `Permission denied on user_data` | Run terminal as Administrator, or change `USER_DATA_DIR` in `.env` |

---

## 📁 Recommended `.env` for Windows

```env
GOOGLE_API_KEY="your_key_here"
BROWSER=edge
BROWSER_INSTANCE_DIR=
USER_DATA_DIR=C:\Users\YourName\AppData\Local\Microsoft\Edge\User Data
```

> Replace `YourName` with your actual Windows username.
> Leave `BROWSER_INSTANCE_DIR` empty unless you know what you're doing.
