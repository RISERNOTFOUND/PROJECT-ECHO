from __future__ import annotations
import asyncio, base64, hashlib, hmac, io, json, logging, os, secrets, time
from contextlib import asynccontextmanager
from collections import defaultdict, deque
from typing import Any
from urllib.parse import urlparse
from pathlib import Path

import httpx
from fastapi import FastAPI, Request, Response, HTTPException, UploadFile, File
from fastapi.responses import StreamingResponse, HTMLResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from PIL import Image, UnidentifiedImageError

try:
    from .runtime_state import state
except ImportError:
    from runtime_state import state

_env_file = Path(__file__).resolve().parent.parent / ".env"
if _env_file.exists():
    for _line in _env_file.read_text(encoding="utf-8").splitlines():
        if "=" in _line and not _line.lstrip().startswith("#"):
            _key, _value = _line.split("=", 1)
            os.environ.setdefault(_key.strip(), _value.strip())

logging.basicConfig(level=os.getenv("ECHO_LOG_LEVEL", "INFO"), format="%(asctime)s %(levelname)s %(message)s")
log = logging.getLogger("echo")
LM_BASE = os.getenv("LM_STUDIO_BASE_URL", "http://127.0.0.1:1234/v1").rstrip("/")
LM_MANAGEMENT = os.getenv("LM_STUDIO_MANAGEMENT_URL", "http://127.0.0.1:1234/api/v1").rstrip("/")
LM_API_TOKEN = os.getenv("LM_STUDIO_API_TOKEN", "")
HOST = os.getenv("ECHO_HOST", "127.0.0.1")
LAN_IP = os.getenv("ECHO_LAN_IP", "")
PORT = int(os.getenv("ECHO_PORT", "8000"))
PASSWORD_HASH = os.getenv("ECHO_PASSWORD_HASH", "")
COOKIE_SECURE = os.getenv("ECHO_COOKIE_SECURE", "0") == "1"
CONTROL_TOKEN = os.getenv("ECHO_CONTROL_TOKEN", "")
SESSION_TTL = int(os.getenv("ECHO_SESSION_TTL_SECONDS", "28800"))
MAX_BODY = 2 * 1024 * 1024
MAX_IMAGE = 5 * 1024 * 1024
MAX_PIXELS = 24_000_000
sessions = state.sessions
login_attempts: dict[str, deque[float]] = defaultdict(deque)

@asynccontextmanager
async def lifespan(app: FastAPI):
    state.__init__()  # A fresh runtime, even if imported by an embedded host.
    log.info("Project Echo started with fresh volatile state")
    yield
    state.clear()
    log.info("Project Echo volatile state cleared")

app = FastAPI(title="Project Echo", docs_url=None, redoc_url=None, lifespan=lifespan)
from pathlib import Path
app.mount("/static", StaticFiles(directory=Path(__file__).resolve().parent.parent / "frontend"), name="static")

@app.middleware("http")
async def security_middleware(request: Request, call_next):
    length = request.headers.get("content-length")
    if length and length.isdigit() and int(length) > MAX_BODY + MAX_IMAGE:
        return JSONResponse({"detail":"Request too large"}, status_code=413)
    response = await call_next(request)
    response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, private"
    response.headers["Pragma"] = "no-cache"
    response.headers["X-Content-Type-Options"] = "nosniff"
    response.headers["X-Frame-Options"] = "DENY"
    response.headers["Referrer-Policy"] = "no-referrer"
    response.headers["Permissions-Policy"] = "camera=(), microphone=(), geolocation=()"
    response.headers["Content-Security-Policy"] = "default-src 'self'; img-src 'self' data: blob:; style-src 'self' 'unsafe-inline'; script-src 'self'; connect-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'"
    return response

def scrypt_hash(password: str) -> str:
    salt = secrets.token_bytes(16)
    derived = hashlib.scrypt(password.encode(), salt=salt, n=2**15, r=8, p=1, dklen=32, maxmem=128 * 1024 * 1024)
    return "scrypt$32768$" + base64.urlsafe_b64encode(salt).decode() + "$" + base64.urlsafe_b64encode(derived).decode()

def verify_password(password: str, encoded: str) -> bool:
    try:
        scheme, n, salt64, hash64 = encoded.split("$", 3)
        if scheme != "scrypt" or int(n) != 32768: return False
        salt = base64.urlsafe_b64decode(salt64); expected = base64.urlsafe_b64decode(hash64)
        actual = hashlib.scrypt(password.encode(), salt=salt, n=32768, r=8, p=1, dklen=len(expected), maxmem=128 * 1024 * 1024)
        return hmac.compare_digest(actual, expected)
    except (ValueError, TypeError): return False

def client_key(request: Request) -> str:
    return request.client.host if request.client else "unknown"

async def authenticated(request: Request, csrf: bool = False) -> dict[str, Any]:
    token = request.cookies.get("echo_session", "")
    record = sessions.get(token)
    if not record or record["expires"] < time.time():
        expired = sessions.pop(token, None)
        if expired:
            for conversation_id in expired.get("conversations", ()):
                state.conversations.pop(conversation_id, None)
        raise HTTPException(401, "Authentication required")
    record["expires"] = time.time() + SESSION_TTL
    if csrf:
        supplied = request.headers.get("x-csrf-token", "")
        if not hmac.compare_digest(supplied, record["csrf"]): raise HTTPException(403, "Invalid request token")
        origin = request.headers.get("origin")
        if origin:
            parsed = urlparse(origin)
            host = request.headers.get("host", "")
            if parsed.netloc.lower() != host.lower(): raise HTTPException(403, "Origin not allowed")
    return record

class LoginBody(BaseModel): password: str = Field(min_length=1, max_length=512)
class MessageBody(BaseModel): conversation_id: str = Field(min_length=1, max_length=80); message: str = Field(min_length=1, max_length=30000); temperature: float = Field(default=0.7, ge=0, le=2)
class CharacterBody(BaseModel): name: str = Field(min_length=1, max_length=64); description: str = Field(default="", max_length=500); system_prompt: str = Field(min_length=1, max_length=8000); accent: str = Field(default="#a78bfa", pattern=r"^#[0-9a-fA-F]{6}$")
class AppearanceBody(BaseModel): theme: str = Field(pattern=r"^(dark|light)$"); wallpaperPosition: str = Field(default="center", max_length=32); backgroundOpacity: float = Field(default=0.28, ge=0, le=0.8); bubbleOpacity: float = Field(default=0.82, ge=0.4, le=1); blur: int = Field(default=2, ge=0, le=20)
class ModelLoadBody(BaseModel): model: str = Field(min_length=1, max_length=300); context_length: int | None = Field(default=None, ge=256, le=1048576)
class ModelUnloadBody(BaseModel): instance_id: str = Field(min_length=1, max_length=300)
class ActiveModelBody(BaseModel): instance_id: str = Field(min_length=1, max_length=300)

def lm_headers() -> dict[str, str]:
    return {"Authorization": f"Bearer {LM_API_TOKEN}"} if LM_API_TOKEN else {}

async def list_lm_models() -> list[dict[str, Any]]:
    async with httpx.AsyncClient(timeout=httpx.Timeout(8, connect=3)) as client:
        response = await client.get(LM_MANAGEMENT + "/models", headers=lm_headers())
    response.raise_for_status()
    data = response.json()
    models = data.get("models")
    if not isinstance(models, list):
        raise ValueError("Unexpected LM Studio model-list response")
    return [model for model in models if isinstance(model, dict)]

@app.get("/api/health")
async def health(): return {"ok": True}

@app.get("/api/auth/status")
async def auth_status(request: Request):
    token = request.cookies.get("echo_session", ""); record = sessions.get(token)
    if record and record["expires"] < time.time():
        sessions.pop(token, None)
        for conversation_id in record.get("conversations", ()):
            state.conversations.pop(conversation_id, None)
        record = None
    return {"authenticated": bool(record and record["expires"] >= time.time()), "csrf_token": record["csrf"] if record else None, "setup_required": not bool(PASSWORD_HASH)}

@app.post("/api/auth/login")
async def login(body: LoginBody, request: Request, response: Response):
    if not PASSWORD_HASH: raise HTTPException(503, "Set ECHO_PASSWORD_HASH before first launch")
    key = client_key(request); attempts = login_attempts[key]; now = time.time()
    while attempts and attempts[0] < now - 300: attempts.popleft()
    if len(attempts) >= 5: raise HTTPException(429, "Too many attempts. Wait a few minutes and try again.")
    attempts.append(now)
    if not verify_password(body.password, PASSWORD_HASH): raise HTTPException(401, "Password was not accepted")
    attempts.clear(); token = secrets.token_urlsafe(32); csrf = secrets.token_urlsafe(32)
    sessions[token] = {"csrf":csrf, "expires":now + SESSION_TTL, "conversations": set()}
    response.set_cookie("echo_session", token, httponly=True, secure=COOKIE_SECURE, samesite="strict", max_age=SESSION_TTL, path="/")
    return {"authenticated":True, "csrf_token":csrf}

@app.post("/api/auth/logout")
async def logout(request: Request):
    record = await authenticated(request, csrf=True); token=request.cookies.get("echo_session", "")
    sessions.pop(token, None)
    for conversation_id in record.get("conversations", ()):
        state.conversations.pop(conversation_id, None)
    response=JSONResponse({"ok":True}); response.delete_cookie("echo_session", path="/", httponly=True, secure=COOKIE_SECURE, samesite="strict")
    return response

@app.post("/api/app/shutdown")
async def controlled_shutdown(request: Request):
    supplied = request.headers.get("x-echo-stop", "")
    host = request.client.host if request.client else ""
    if host not in {"127.0.0.1", "::1", "testclient", LAN_IP} or not CONTROL_TOKEN or not hmac.compare_digest(supplied, CONTROL_TOKEN):
        raise HTTPException(403, "Shutdown request denied")
    server = getattr(app.state, "uvicorn_server", None)
    if server is None:
        raise HTTPException(503, "Server control is unavailable")
    server.should_exit = True
    return {"ok": True, "message": "Graceful shutdown requested"}

@app.get("/api/ai/status")
async def ai_status(request: Request):
    await authenticated(request)
    try:
        models = await list_lm_models()
        loaded = [inst for model in models for inst in model.get("loaded_instances", []) if isinstance(inst, dict)]
        active = state.active_model or (loaded[0].get("id") if loaded else None)
        active_model=next((m for m in models if any(i.get("id")==active for i in m.get("loaded_instances",[]) if isinstance(i,dict))),None); return {"connected":True,"models":len(models),"active_model":active,"model":(active_model or {}).get("display_name") or (active_model or {}).get("key"),"loaded_count":len(loaded)}
    except (httpx.HTTPError, ValueError):
        return {"connected":False,"models":0,"active_model":None,"loaded_count":0,"message":"LM Studio management API is unavailable."}

@app.get("/api/models")
async def get_models(request: Request):
    await authenticated(request)
    try:
        models = await list_lm_models()
        loaded = [inst for model in models for inst in model.get("loaded_instances", []) if isinstance(inst, dict)]
        if state.active_model not in {inst.get("id") for inst in loaded}:
            state.active_model = loaded[0].get("id") if loaded else None
        return {"connected":True,"models":models,"active_model":state.active_model}
    except (httpx.HTTPError, ValueError):
        return JSONResponse({"connected":False,"models":[],"active_model":state.active_model,"message":"LM Studio REST API v1 could not be reached or returned an unsupported response."},status_code=502)

@app.post("/api/models/load")
async def load_model(body: ModelLoadBody, request: Request):
    await authenticated(request, csrf=True)
    try:
        models = await list_lm_models()
    except (httpx.HTTPError, ValueError): raise HTTPException(502,"LM Studio model API is unavailable")
    model = next((m for m in models if m.get("key")==body.model),None)
    if model is None: raise HTTPException(404,"That model is not in LM Studio's available model list")
    if model.get("type") not in {"llm","decision"}: raise HTTPException(400,"Only language models can be selected for chat")
    if any(i.get("id") for i in model.get("loaded_instances",[]) if isinstance(i,dict)):
        return {"ok":True,"already_loaded":True,"instances":model.get("loaded_instances",[])}
    payload={"model":body.model,"echo_load_config":True}
    if body.context_length: payload["context_length"]=body.context_length
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(900,connect=5)) as client:
            response=await client.post(LM_MANAGEMENT+"/models/load",headers=lm_headers(),json=payload)
        response.raise_for_status(); result=response.json()
        instance_id=result.get("instance_id")
        if result.get("status")!="loaded" or not instance_id: raise HTTPException(502,"LM Studio returned no confirmed loaded model instance")
        state.active_model=instance_id
        return {"ok":True,"instance_id":instance_id,"load_time_seconds":result.get("load_time_seconds"),"load_config":result.get("load_config")}
    except httpx.TimeoutException: raise HTTPException(504,"Model loading timed out; check LM Studio for its current state")
    except httpx.HTTPError: raise HTTPException(502,"LM Studio failed to load the selected model")

@app.post("/api/models/unload")
async def unload_model(body: ModelUnloadBody, request: Request):
    await authenticated(request, csrf=True)
    try: models=await list_lm_models()
    except (httpx.HTTPError, ValueError): raise HTTPException(502,"LM Studio model API is unavailable")
    known={i.get("id") for m in models for i in m.get("loaded_instances",[]) if isinstance(i,dict)}
    if body.instance_id not in known: raise HTTPException(404,"That loaded model instance was not found")
    try:
        async with httpx.AsyncClient(timeout=httpx.Timeout(120,connect=5)) as client:
            response=await client.post(LM_MANAGEMENT+"/models/unload",headers=lm_headers(),json={"instance_id":body.instance_id})
        response.raise_for_status()
        if state.active_model==body.instance_id: state.active_model=None
        return {"ok":True,"instance_id":body.instance_id}
    except httpx.TimeoutException: raise HTTPException(504,"Model unload timed out")
    except httpx.HTTPError: raise HTTPException(502,"LM Studio failed to unload the selected model")

@app.put("/api/models/active")
async def set_active_model(body: ActiveModelBody, request: Request):
    await authenticated(request, csrf=True)
    try: models=await list_lm_models()
    except (httpx.HTTPError, ValueError): raise HTTPException(502,"LM Studio model API is unavailable")
    loaded={i.get("id") for m in models if m.get("type") in {"llm","decision"} for i in m.get("loaded_instances",[]) if isinstance(i,dict)}
    if body.instance_id not in loaded: raise HTTPException(404,"Choose a currently loaded language model")
    state.active_model=body.instance_id
    return {"ok":True,"active_model":state.active_model}

@app.get("/api/settings/character")
async def get_character(request: Request):
    await authenticated(request)
    return {k:v for k,v in state.character.items() if k != "avatar"} | {"system_prompt":state.system_prompt,"avatar":state.character["avatar"]}

@app.put("/api/settings/character")
async def set_character(body: CharacterBody, request: Request):
    await authenticated(request, csrf=True)
    state.character.update(name=body.name, description=body.description, accent=body.accent)
    state.system_prompt=body.system_prompt
    return {"ok":True}

@app.get("/api/settings/appearance")
async def get_appearance(request: Request):
    await authenticated(request); return state.appearance

@app.put("/api/settings/appearance")
async def set_appearance(body: AppearanceBody, request: Request):
    await authenticated(request, csrf=True); state.appearance.update(body.model_dump()); return {"ok":True}

async def read_image(file: UploadFile):
    if file.content_type not in {"image/jpeg","image/png","image/webp"}: raise HTTPException(415,"Use a JPEG, PNG, or WebP image")
    raw=await file.read(MAX_IMAGE+1)
    if not raw or len(raw)>MAX_IMAGE: raise HTTPException(413,"Image must be at most 5 MB")
    try:
        with Image.open(io.BytesIO(raw)) as im:
            if im.format not in {"JPEG","PNG","WEBP"}: raise HTTPException(415,"Unsupported image content")
            if im.width*im.height>MAX_PIXELS: raise HTTPException(413,"Image dimensions are too large")
            im.verify()
            mime={"JPEG":"image/jpeg","PNG":"image/png","WEBP":"image/webp"}[im.format]
            return raw,mime
    except (UnidentifiedImageError, OSError): raise HTTPException(415,"File is not a valid image")

@app.post("/api/uploads/wallpaper")
async def upload_wallpaper(request: Request, file: UploadFile = File(...)):
    await authenticated(request, csrf=True); raw,mime=await read_image(file); state.wallpaper=raw; state.wallpaper_mime=mime; return {"ok":True,"mime":mime}

@app.post("/api/uploads/avatar")
async def upload_avatar(request: Request, file: UploadFile = File(...)):
    await authenticated(request, csrf=True); raw,mime=await read_image(file)
    state.character["avatar"]="data:"+mime+";base64,"+base64.b64encode(raw).decode(); return {"ok":True}

@app.delete("/api/uploads/wallpaper")
async def delete_wallpaper(request: Request):
    await authenticated(request, csrf=True); state.wallpaper=None; state.wallpaper_mime=None; return {"ok":True}

@app.post("/api/chat/clear")
async def clear_chat(request: Request):
    await authenticated(request, csrf=True); body=await request.json(); cid=str(body.get("conversation_id", ""))
    if not cid or len(cid)>80: raise HTTPException(400,"Invalid conversation id")
    state.conversations.pop(cid,None); return {"ok":True}

@app.post("/api/chat/stream")
async def chat_stream(body: MessageBody, request: Request):
    session = await authenticated(request, csrf=True)
    try:
        models=await list_lm_models()
        loaded=[i.get("id") for m in models if m.get("type") in {"llm","decision"} for i in m.get("loaded_instances",[]) if isinstance(i,dict) and i.get("id")]
        if state.active_model not in loaded: state.active_model=loaded[0] if loaded else None
        model_id=state.active_model
        if not model_id: raise HTTPException(503,"LM Studio has no loaded language model. Load one in Model Manager.")
    except (httpx.HTTPError, ValueError): raise HTTPException(503,"LM Studio model API is unavailable")
    history=state.conversations.setdefault(body.conversation_id, [])
    session.setdefault("conversations", set()).add(body.conversation_id)
    history.append({"role":"user","content":body.message})
    payload={"model":model_id,"messages":[{"role":"system","content":state.system_prompt},*history],"temperature":body.temperature,"stream":True}
    async def generate():
        assistant=[]
        try:
            async with httpx.AsyncClient(timeout=httpx.Timeout(120,connect=4)) as client:
                async with client.stream("POST",LM_BASE+"/chat/completions",json=payload) as upstream:
                    if upstream.status_code>=400:
                        if history and history[-1].get("role")=="user": history.pop()
                        yield "event: error\ndata: LM Studio returned an error. Check that a model is loaded.\n\n"; return
                    async for line in upstream.aiter_lines():
                        if not line.startswith("data:"): continue
                        data=line[5:].strip()
                        if data=="[DONE]": break
                        try: obj=json.loads(data); piece=obj["choices"][0].get("delta",{}).get("content","")
                        except (ValueError,KeyError,IndexError,TypeError): continue
                        if piece:
                            assistant.append(piece); yield "data: "+json.dumps({"text":piece},ensure_ascii=False)+"\n\n"
            if assistant: history.append({"role":"assistant","content":"".join(assistant)})
            if not assistant: history.pop()
        except (httpx.HTTPError, asyncio.CancelledError):
            if history and history[-1].get("role")=="user": history.pop()
            if isinstance(__import__('sys').exc_info()[1], asyncio.CancelledError): raise
            yield "event: error\ndata: Could not reach LM Studio.\n\n"
    return StreamingResponse(generate(),media_type="text/event-stream",headers={"Cache-Control":"no-store","X-Accel-Buffering":"no"})

@app.get("/api/settings/wallpaper")
async def get_wallpaper(request: Request):
    await authenticated(request)
    if not state.wallpaper: raise HTTPException(404,"No wallpaper")
    return Response(state.wallpaper,media_type=state.wallpaper_mime,headers={"Cache-Control":"no-store"})

@app.get("/")
async def index():
    from pathlib import Path
    return HTMLResponse(Path(__file__).resolve().parent.parent.joinpath("frontend/index.html").read_text(encoding="utf-8"))
