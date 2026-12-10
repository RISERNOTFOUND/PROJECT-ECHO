# Security and privacy notes

Echo is designed for local use on a computer you control. It has not had a professional penetration test, so please don't treat it as a hardened public-facing service.

## Protect the network connection

Echo listens for HTTPS on the PC's private Wi-Fi address. A separate HTTP endpoint is used only to download the public certificate profile. On Windows, setup can add a firewall rule for local-network devices when the network is marked **Private**. Don't use that setting on public Wi-Fi, and don't forward Echo's ports through your router to the Internet.

Echo creates a local certificate authority so your phone can trust the HTTPS connection. The private key is kept in the ignored `config` folder. Keep that key to yourself. The app makes a temporary server certificate and stop token in `.tmp`; a clean shutdown removes them.

Sign-in uses a salted scrypt hash, not a saved plaintext password. Sessions are random, stored in HttpOnly and SameSite=Strict cookies, and marked Secure over HTTPS. Changes to chat or settings require a CSRF token, and the app checks the request Origin when a browser supplies it. Failed sign-ins are rate-limited. Request logs are disabled, and Echo doesn't log prompts, passwords, session tokens or uploaded image contents.

Uploads are limited to JPEG, PNG and WebP. Echo checks the decoded image format, file size (5 MiB maximum) and dimensions (24 million pixels maximum) before keeping the image in memory.

## What Echo keeps while it runs

Chats, generated replies, character settings, system prompts, images, wallpaper, appearance, model selection and sign-in sessions exist in application memory for the current run. There is no chat database, transcript file, LocalStorage or IndexedDB. A clean shutdown drops those in-memory references.

That is not the same as securely overwriting every copy. A crash may skip cleanup, and the operating system, browser, backup tools or LM Studio may keep data of their own. See [the privacy guide](docs/PRIVACY.md) for those limits.

If you find a security issue, please don't post exploit details or private data in a public issue. Repository maintainers should enable GitHub's private vulnerability reporting before inviting reports.
