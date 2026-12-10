# Developing Echo

The frontend is plain HTML, CSS and JavaScript. You don't need to build it or install Node packages. The backend runs on Python 3.11 or newer.

From the project folder, create a virtual environment, install the pinned packages, and run the checks:

```powershell
python -m venv .venv
.venv\Scripts\python.exe -m pip install -r backend\requirements-lock.txt
.venv\Scripts\python.exe -m py_compile backend\*.py scripts\*.py
.venv\Scripts\python.exe scripts\smoke_check.py
node --check frontend\app.js
node --check frontend\model-manager.js
```

On macOS or Linux, activate `.venv` with the command for your shell and use `python` in place of `.venv\Scripts\python.exe`.

The smoke check starts a small local mock in place of LM Studio. It helps catch broken request and streaming flows, but it can't tell you how a real model responds. For that, start your own local LM Studio server and try a harmless sample prompt.

Before sending a change, check it with a keyboard and a phone-sized screen. Keep the reduced-motion setting working, and don't add storage for chats or custom settings without first discussing the privacy change. Leave out `.env`, certificates, logs, uploads, model files, and screenshots that show private content.

