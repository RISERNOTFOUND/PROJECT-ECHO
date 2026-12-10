# PROJECT ECHO

Echo is a private chat app that runs on your computer and talks to models served by LM Studio. Your chats and custom settings stay in the running app's memory and start over when you stop the server.

Built by **RISERNOTFOUND**.

## What you can do

- See which chat models LM Studio has installed, load or unload them, and choose one for chat.
- Watch replies arrive as they are generated.
- Give Echo a name, avatar and system prompt for the current session.
- Add a wallpaper and adjust the look of the chat.
- Use the same app on a desktop or a phone. The mobile layout has a slide-out menu and larger touch targets.

Echo does not include model weights. You choose and install a model in LM Studio yourself.

## What runs where

The browser shows the interface. A small FastAPI server handles sign-in, keeps chat and settings in memory, and sends chat requests to LM Studio on the same computer. The frontend is plain HTML, CSS and JavaScript, so there is no Node.js build step. For more detail, see [the architecture guide](docs/ARCHITECTURE.md) and [the privacy guide](docs/PRIVACY.md).

## What you need

- Windows 10 or 11 for the supplied batch files.
- Python 3.11 or newer.
- LM Studio, with a chat model installed and its local server turned on, if you want AI responses.

Echo has no Node.js or npm dependency. Manual macOS and Linux steps are in [INSTALLATION.md](INSTALLATION.md), but those platforms have not had the same testing as Windows.

## Get started on Windows

1. Put this project in a folder you can write to.
2. Run `setup_echo.bat`. If you want to connect from your iPhone, first mark your trusted Wi-Fi as **Private** in Windows, then run setup as Administrator so it can add the local-network firewall rule.
3. Setup creates a Python environment in the project folder and asks you to choose an app password if you have not set one yet.
4. Start LM Studio's local server, then double-click `start_echo.bat`.
5. Open the HTTPS address printed in the server window on your computer.

To use an iPhone, connect it to the same Wi-Fi and open the certificate profile URL printed by Echo. Install the profile in iPhone Settings, then turn on full trust in **Settings > General > About > Certificate Trust Settings**. After that, open Echo's HTTPS address in Safari. The certificate setup is required; don't bypass a Safari certificate warning. The step-by-step instructions are in [INSTALLATION.md](INSTALLATION.md).

Stop Echo with `stop_echo.bat` or Ctrl+C in its server window. `make_password.bat` sets a password; if a password already exists, it starts the reset flow. You can also run `reset_password.bat` directly.

## LM Studio settings

By default, Echo checks LM Studio at `http://127.0.0.1:1234/v1` for chat and `http://127.0.0.1:1234/api/v1` for model management. If your LM Studio server uses different addresses, you can change them with environment settings; see [Configuration](docs/CONFIGURATION.md). Model selection lasts only until Echo stops.

## Working on Echo

There is no frontend build command. Install the pinned Python packages and follow [the development guide](docs/DEVELOPMENT.md) to run the checks. The smoke test talks to a small mock server; it checks the API flow, but it does not prove that a real model works.

This repository does not include screenshots. Any screenshots added later should come from the running app and have private content removed.

## A note about privacy and security

Echo clears its in-memory state when it shuts down cleanly, but that is not a promise of forensic erasure. A browser, operating system, backup system or LM Studio may keep its own data. The local HTTPS certificate key must stay on your computer. The Windows firewall rule is limited to local-network devices on a Private network; don't expose Echo on public Wi-Fi or forward its ports to the Internet. Echo has not had a professional security audit. Read [SECURITY.md](SECURITY.md) before using it with sensitive conversations.

## Contributing and license

If you'd like to contribute, start with [CONTRIBUTING.md](CONTRIBUTING.md) and [CODE_OF_CONDUCT.md](CODE_OF_CONDUCT.md). PROJECT ECHO is offered under the MIT License. That license applies to Echo's source; third-party packages and LM Studio models have their own terms. See [third-party notices](THIRD_PARTY_NOTICES.md) and [CHANGELOG.md](CHANGELOG.md).

