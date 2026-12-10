# Contributing to Echo

Thanks for taking the time to help with Echo. Small, focused changes are easier to review, so please open an issue first if you're planning a larger change.

## A few things to keep in mind

Echo is meant to forget its conversations and custom settings when it stops. Please don't add a database, browser storage, or transcript files without discussing that privacy change first. Also keep passwords, tokens, certificates, chats, uploads, model files and machine-specific network details out of commits.

The interface is plain HTML, CSS and JavaScript today. If you'd like to add a package, explain what it improves and check its license, upkeep, accessibility and phone performance first.

## Before you send a change

Use Python 3.11 or newer. From the project folder, install `backend/requirements-lock.txt` into a virtual environment and run:

```powershell
python -m py_compile backend/*.py scripts/*.py
python scripts/smoke_check.py
node --check frontend/app.js
node --check frontend/model-manager.js
```

The smoke test talks to a mock LM Studio endpoint. It checks the request flow, but it can't tell us whether a real model gives a good answer. For a manual test, use a local model and a harmless sample prompt.

In your pull request, say what changed, how you checked it, and anything you didn't get to verify. Screenshots should come from the running app and have personal information removed. Please don't attach certificates, model weights, logs or chat transcripts.

