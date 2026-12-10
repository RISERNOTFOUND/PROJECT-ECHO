# What Echo keeps, and what it can't clear

While Echo is running, it keeps chats and replies, character names and avatars, system prompts, wallpaper, appearance settings, sessions, selected model and uploaded image bytes in application memory. When you start Echo again, it begins with default settings and empty conversations.

Echo does not write your chat or custom settings to a database or JSON file, and the browser does not use LocalStorage or IndexedDB for them. The local `.env` file stores the password hash and connection settings. The Python environment and package cache store software. The local certificate key stores device trust. These files are not chat history.

When Echo shuts down normally, it drops its in-memory references and deletes the temporary server certificate, key and stop token. If the process crashes or the computer loses power, cleanup may not run. Even after a clean shutdown, we cannot promise that every bit of memory was overwritten. Browsers, backups, operating-system swap/pagefiles, crash dumps and LM Studio can retain their own copies or logs. Those are outside Echo's control, so check their settings too if you handle private information.
