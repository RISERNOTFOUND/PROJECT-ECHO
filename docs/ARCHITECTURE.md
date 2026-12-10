# How Echo fits together

Echo is intentionally small. Your browser loads a static page, a Python server handles app requests, and LM Studio runs the model on the same computer.

```text
Browser -- HTTPS --> Echo server -- local API --> LM Studio
                           |
                           +-- in-memory app state
```

The main pieces are:

- `frontend/` contains the chat, model manager and customization screens. It uses the browser's built-in HTML, CSS and JavaScript support.
- `backend/main.py` handles sign-in, chat, model requests, settings and image validation.
- `backend/runtime_state.py` holds current chats, sessions, uploaded images and settings. It starts with defaults and clears those values during a clean shutdown.
- `backend/serve.py` finds a private network address, creates the local HTTPS certificates, and starts the web server. A small HTTP endpoint serves only the public certificate profile and a redirect to HTTPS.
- `scripts/` contains password setup and shutdown helpers. The smoke check talks to a mock model server.

The certificate authority's private key stays on the computer and is ignored by Git. The shorter-lived server certificate, key and shutdown token live in `.tmp` and are removed when Echo exits cleanly.

## A chat request, in plain terms

After you sign in, Echo gives the browser a session cookie and a CSRF token. When you send a message, the server checks the session and token, adds the message to its in-memory conversation, and sends the conversation to the selected loaded model in LM Studio. Echo forwards the response chunks to the page as they arrive. When you log out or the session expires, the related chat is removed from memory. On a clean server shutdown, the rest of the runtime state is cleared too.

LM Studio is a separate program. Its logs and runtime behavior are outside Echo's control, just like browser caches and operating-system memory management.
