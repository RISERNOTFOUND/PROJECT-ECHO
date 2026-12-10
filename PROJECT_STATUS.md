# Project Echo development and release report

## Status

Estimated feature completion is **85%**. The local chat app, auth, model management, live LM Studio generation, volatile customization, responsive layouts, and private-address HTTPS server are implemented. Public release preparation is underway; publication has not been approved or performed.

Working: authenticated chat; model discovery/load/unload/select; streamed responses; runtime-only character, prompt, avatar, wallpaper and appearance settings; responsive navigation; local HTTPS and certificate profile; setup/start/stop/password scripts.

Incomplete: physical iPhone/Safari and Photos-picker validation; full accessibility, load/performance and professional security audit; Markdown/code rendering, copy/regenerate, command palette and PWA. Actual iPhone access requires the owner to install/trust the local certificate and configure the host firewall for a trusted private network.

## Files and release scope

Application files are grouped under `backend/`, `frontend/`, and `scripts/`. Root-level release assets include batch launchers, `.env.example`, documentation, `LICENSE`, dependency lock, contribution guidance, and `.gitignore`. `docs/` contains architecture, configuration, privacy, and development guides. No third-party UI repositories or model weights are bundled.

Excluded from source control: `.env`, virtual environments, caches, runtime temp files, bytecode, local certificates/private keys, uploads, logs, databases, OS/IDE artifacts, and model weights. The local `.env`, generated root CA, temporary files and project environment remain on the machine. There is no pre-existing Git history to audit.

## LM Studio

The management client defaults to `http://127.0.0.1:1234/api/v1`; chat defaults to `http://127.0.0.1:1234/v1/chat/completions`. The Model Manager discovered locally installed models. One actual local 4B model was loaded and selected; a real prompt produced a short greeting in the Echo interface, with HTTP 200 from LM Studio. Model identity is omitted from this public-facing report because it reflects one installation, not a project requirement. No model weights are included. A model named Bionic was not found locally, so Bionic-specific generation is not claimed.

The protocol smoke suite uses a local mock service for discovery, loading, switching, unloading and chunked SSE; it is not evidence of real model inference.

## Authentication, security and privacy

The app uses a salted scrypt hash in ignored `.env`, random HttpOnly/SameSite=Strict sessions, Secure cookies over HTTPS, CSRF tokens, same-host Origin checks, login throttling, image content/size/dimension validation and restrictive response headers. Server access logging is disabled. It has not had a professional penetration test.

Chats, generated messages, sessions, character values, prompts, uploaded images, wallpapers, appearance and selected model are process-memory data. No database, transcript file, LocalStorage or IndexedDB stores user content. Graceful shutdown clears references and deletes temporary control/TLS material. Root CA keys are installation-specific and excluded from the repository. Cleanup does not guarantee forensic erasure; OS swap, crash dumps, browser caches, snapshots/backups and LM Studio logs remain outside application control.

## Design and responsiveness

The app uses an original midnight/violet visual system, subtle glass surfaces, restrained CSS motion, reduced-motion support, responsive settings and a mobile nav drawer. An emulated 390 × 844 viewport previously showed no horizontal overflow. A real iPhone and its native photo picker have not been tested.

## Test summary

| Test | Expected | Actual | Result |
|---|---|---|---|
| Project setup | Dependencies installed locally | Project-local Python environment and dependencies installed | PASS |
| Startup | Fresh state and HTTPS listener | Fresh-state log and HTTPS listener observed | PASS |
| TLS/API | CA verifies server and endpoints respond | Local CA-verified health and auth endpoints returned HTTP 200 | PASS |
| Certificate profile | iOS profile downloads | Profile endpoint returned valid plist payload | PASS |
| Auth | Password login and protection work | Browser login plus mock correct/incorrect and cookie checks | PASS |
| LM Studio model listing | Actual local catalog appears | Models displayed in Model Manager | PASS |
| Model loading/selection | Model instance selected | Local 4B model shown active | PASS |
| Real generation | Actual model answers | Greeting rendered in Echo; LM Studio returned HTTP 200 | PASS |
| Streaming cadence | Token-level real timing measured | Mock multi-chunk stream covered; actual per-token cadence not measured | PARTIAL |
| Uploads | Valid image accepted; invalid content rejected | Backend validation covered by mock suite; iPhone Photos path not tested | PARTIAL |
| iPhone viewport | Layout fits mobile width | Emulated viewport review passed; real Safari not tested | PARTIAL |
| Same-Wi-Fi physical device | iPhone opens trusted app | Not performed; requires manual profile trust/firewall setup | NOT TESTED |
| Shutdown | State clears on graceful stop | Stop batch received success and listener closed | PASS |
| A11y/performance | Full audit passes | Not fully audited | NOT TESTED |

The frontend has no compilation/build step and no TypeScript source. Python syntax and dependency checks were run during development; further release checks are listed in `docs/DEVELOPMENT.md`.

## Startup and known release gaps

On Windows, run `setup_echo.bat`, start LM Studio, then run `start_echo.bat`. The server prints the current app and certificate-profile URLs. On a trusted private Wi-Fi, install the iPhone profile and enable full trust before opening the HTTPS address. Stop with `stop_echo.bat` or Ctrl+C. Run `make_password.bat` or `reset_password.bat` to configure credentials.

The app is not yet verified on a physical iPhone. Administrator permission may be needed to configure a scoped Windows Firewall rule. No push or public repository creation has occurred. An initial Git commit is withheld until the staged security review is complete and a non-personal commit identity is available.
