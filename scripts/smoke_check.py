"""Backend checks using a local OpenAI-compatible stub; no real model is used."""
import asyncio, base64, hashlib, io, os, secrets, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
salt = secrets.token_bytes(16)
digest = hashlib.scrypt(b"smoke-test-password", salt=salt, n=32768, r=8, p=1, dklen=32, maxmem=128*1024*1024)
enc = lambda b: base64.urlsafe_b64encode(b).decode()
os.environ["ECHO_PASSWORD_HASH"] = f"scrypt$32768${enc(salt)}${enc(digest)}"
os.environ["LM_STUDIO_BASE_URL"] = "http://127.0.0.1:18341/v1"
os.environ["LM_STUDIO_MANAGEMENT_URL"] = "http://127.0.0.1:18341/api/v1"
class MockLM(BaseHTTPRequestHandler):
    selected = None
    models = [
        {"key":"echo-smoke-model","display_name":"Echo Smoke","type":"llm","architecture":"test","quantization":{"name":"Q4"},"size_bytes":1024,"max_context_length":4096,"loaded_instances":[]},
        {"key":"echo-second-model","display_name":"Echo Second","type":"llm","architecture":"test","quantization":{"name":"Q5"},"size_bytes":2048,"max_context_length":8192,"loaded_instances":[]},
    ]
    def log_message(self, *_): pass
    def do_GET(self):
        import json
        b=json.dumps({"models":MockLM.models}).encode()
        self.send_response(200); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
    def do_POST(self):
        import json
        data=json.loads(self.rfile.read(int(self.headers.get("Content-Length","0"))))
        if self.path.endswith('/models/load'):
            model=next(m for m in MockLM.models if m['key']==data['model'])
            model['loaded_instances']=[{"id":model['key'],"config":{"context_length":2048}}]
            out=json.dumps({"status":"loaded","instance_id":model['key'],"load_time_seconds":0.25,"load_config":{"context_length":2048}}).encode()
            self.send_response(200);self.send_header('Content-Length',str(len(out)));self.end_headers();self.wfile.write(out);return
        if self.path.endswith('/models/unload'):
            for model in MockLM.models:
                model['loaded_instances']=[i for i in model['loaded_instances'] if i['id']!=data['instance_id']]
            out=json.dumps({"instance_id":data['instance_id']}).encode()
            self.send_response(200);self.send_header('Content-Length',str(len(out)));self.end_headers();self.wfile.write(out);return
        MockLM.selected=data.get('model')
        b=b'data: {"choices":[{"delta":{"content":"Local "}}]}\n\ndata: {"choices":[{"delta":{"content":"stream verified."}}]}\n\ndata: [DONE]\n\n'
        self.send_response(200); self.send_header("Content-Type","text/event-stream"); self.send_header("Content-Length",str(len(b))); self.end_headers(); self.wfile.write(b)
server=ThreadingHTTPServer(("127.0.0.1",18341),MockLM)
threading.Thread(target=server.serve_forever,daemon=True).start()
from backend.main import app, state, sessions
import httpx
results=[]
def check(name, ok, evidence):
    results.append(bool(ok)); print(f"{'PASS' if ok else 'FAIL'} | {name} | {evidence}",flush=True)
async def run():
    transport=httpx.ASGITransport(app=app)
    async with app.router.lifespan_context(app):
        async with httpx.AsyncClient(transport=transport,base_url="http://test") as c:
            s=(await c.get('/api/auth/status')).json(); check('fresh defaults',not state.conversations and state.character['name']=='Echo' and state.system_prompt.startswith('You are Echo'),'empty chats and default character/prompt')
            r=await c.get('/api/ai/status'); check('unauthenticated API blocked',r.status_code==401,f'HTTP {r.status_code}')
            r=await c.post('/api/auth/login',json={'password':'wrong'}); check('incorrect password rejected',r.status_code==401,f'HTTP {r.status_code}')
            r=await c.post('/api/auth/login',json={'password':'smoke-test-password'}); csrf=r.json().get('csrf_token',''); check('login and HttpOnly cookie',r.status_code==200 and csrf and 'httponly' in r.headers.get('set-cookie','').lower(),f'HTTP {r.status_code}; HttpOnly cookie')
            check('no-store header',r.headers.get('cache-control','').startswith('no-store'),r.headers.get('cache-control','missing'))
            r=await c.get('/api/models'); check('model discovery',r.status_code==200 and r.json().get('connected') and len(r.json().get('models',[]))==2 and r.json().get('active_model') is None,f"{len(r.json().get('models',[]))} models; none loaded")
            r=await c.post('/api/models/load',headers={'X-CSRF-Token':csrf},json={'model':'echo-smoke-model'}); check('model load operation',r.status_code==200 and r.json().get('instance_id')=='echo-smoke-model',f"HTTP {r.status_code}; confirmed instance {r.json().get('instance_id')}")
            r=await c.post('/api/models/load',headers={'X-CSRF-Token':csrf},json={'model':'echo-second-model'}); check('second model load operation',r.status_code==200 and r.json().get('instance_id')=='echo-second-model',f"HTTP {r.status_code}; confirmed instance {r.json().get('instance_id')}")
            r=await c.put('/api/models/active',headers={'X-CSRF-Token':csrf},json={'instance_id':'echo-second-model'}); check('active model switching',r.status_code==200 and state.active_model=='echo-second-model',f"active instance={state.active_model}")
            h={'X-CSRF-Token':csrf}
            r=await c.put('/api/settings/character',json={'name':'Temp','system_prompt':'x'}); check('CSRF enforcement',r.status_code==403,f'HTTP {r.status_code} without token')
            r=await c.put('/api/settings/appearance',headers={**h,'Origin':'https://attacker.invalid'},json={'theme':'dark','wallpaperPosition':'center','backgroundOpacity':.28,'bubbleOpacity':.82,'blur':2}); check('cross-origin request rejected',r.status_code==403,f'HTTP {r.status_code} from untrusted Origin')
            h={'X-CSRF-Token':csrf}; r=await c.put('/api/settings/character',headers=h,json={'name':'Temp','description':'test','system_prompt':'private prompt','accent':'#aabbcc'}); check('character and prompt RAM settings',r.status_code==200 and state.system_prompt=='private prompt',f'HTTP {r.status_code}; memory values set')
            r=await c.post('/api/uploads/wallpaper',headers=h,files={'file':('x.txt',b'not image','text/plain')}); check('invalid upload rejected',r.status_code==415,f'HTTP {r.status_code}')
            from PIL import Image
            im=Image.new('RGB',(3,3),(120,80,180)); buf=io.BytesIO(); im.save(buf,format='PNG')
            r=await c.post('/api/uploads/wallpaper',headers=h,files={'file':('x.png',buf.getvalue(),'image/png')}); check('valid upload held in RAM',r.status_code==200 and state.wallpaper is not None,f'HTTP {r.status_code}; {len(state.wallpaper or b"")} bytes')
            r=await c.post('/api/chat/stream',headers=h,json={'conversation_id':'smoke-chat','message':'Hello','temperature':.4}); check('SSE chat stream',r.status_code==200 and 'Local ' in r.text and 'stream verified.' in r.text,'both response chunks returned')
            check('selected model used for chat',MockLM.selected=='echo-second-model',f'model={MockLM.selected!r}')
            check('conversation stored in server RAM',len(state.conversations.get('smoke-chat',[]))==2,'user and assistant messages in process dict')
            r=await c.post('/api/chat/clear',headers=h,json={'conversation_id':'smoke-chat'}); check('clear conversation',r.status_code==200 and 'smoke-chat' not in state.conversations,f'HTTP {r.status_code}; dict entry removed')
            r=await c.post('/api/models/unload',headers={'X-CSRF-Token':csrf},json={'instance_id':'echo-second-model'}); check('model unload operation',r.status_code==200 and not any(i['id']=='echo-second-model' for m in MockLM.models for i in m['loaded_instances']),f'HTTP {r.status_code}; instance removed')
            await c.post('/api/chat/stream',headers=h,json={'conversation_id':'expiry-chat','message':'expire','temperature':.3}); token=c.cookies.get('echo_session'); sessions[token]['expires']=time.time()-1
            r=await c.get('/api/auth/status'); check('expiry clears associated chat',not r.json()['authenticated'] and 'expiry-chat' not in state.conversations,'session expired; chat entry absent')
    check('shutdown clears runtime references',not state.sessions and not state.conversations and state.wallpaper is None and not state.character and not state.system_prompt,'session, chat, image, character and prompt references cleared')
    async with app.router.lifespan_context(app):
        check('restart starts fresh',not state.conversations and state.character.get('name')=='Echo' and state.system_prompt.startswith('You are Echo'),'fresh empty chat and defaults')
try:
    asyncio.run(run())
finally:
    server.shutdown(); server.server_close()
print(f"RESULT: {sum(results)}/{len(results)} passed")
if not all(results): raise SystemExit(1)
