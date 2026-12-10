"""Project Echo in-memory data model. Never add disk persistence here."""
from __future__ import annotations
from dataclasses import dataclass, field
from threading import RLock
from typing import Any

@dataclass
class RuntimeState:
    conversations: dict[str, list[dict[str, str]]] = field(default_factory=dict)
    character: dict[str, Any] = field(default_factory=lambda: {"name": "Echo", "description": "A thoughtful local companion.", "accent": "#a78bfa", "avatar": None})
    system_prompt: str = "You are Echo, a helpful and thoughtful assistant."
    wallpaper: bytes | None = None
    wallpaper_mime: str | None = None
    appearance: dict[str, Any] = field(default_factory=lambda: {"theme": "dark", "wallpaperPosition": "center", "backgroundOpacity": 0.28, "bubbleOpacity": 0.82, "blur": 2})
    sessions: dict[str, dict[str, Any]] = field(default_factory=dict)
    uploads: dict[str, bytes] = field(default_factory=dict)
    active_model: str | None = None
    _lock: RLock = field(default_factory=RLock, repr=False)

    def clear(self) -> None:
        with self._lock:
            self.conversations.clear(); self.sessions.clear(); self.uploads.clear()
            self.character.clear(); self.system_prompt = ""; self.wallpaper = None; self.wallpaper_mime = None; self.appearance.clear()
            self.active_model = None

state = RuntimeState()
