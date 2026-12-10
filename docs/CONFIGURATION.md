# Configuration

Most people can leave Echo's settings alone. The defaults work with LM Studio's local server. If your setup is different, add the relevant environment variables to your ignored `.env` file. `.env.example` shows the safe starting values; it contains no real password or token.

For the app password, use `make_password.bat` or `scripts/make_password.py`. They ask for it without showing what you type and save only a salted hash. Don't put a plaintext password in `.env`.

| Setting | Default | What it changes |
|---|---|---|
| `ECHO_PASSWORD_HASH` | Set by the password script | Salted scrypt hash used at sign-in |
| `LM_STUDIO_BASE_URL` | `http://127.0.0.1:1234/v1` | LM Studio's chat API address |
| `LM_STUDIO_MANAGEMENT_URL` | `http://127.0.0.1:1234/api/v1` | LM Studio's model list/load API |
| `LM_STUDIO_API_TOKEN` | Empty | Optional token, if LM Studio asks for one |
| `ECHO_SESSION_TTL_SECONDS` | `28800` | How long an inactive session lasts |
| `ECHO_PORT` | `8443` | HTTPS port for the Echo app |
| `ECHO_CERT_PORT` | `8000` | Port used to download the iPhone trust profile |
| `ECHO_LAN_IP` | Detected automatically | Use this if Echo picks the wrong private network adapter |

When you launch Echo with `start_echo.bat`, it turns on Secure cookies for the HTTPS site. Model selection is kept only until the server stops.
