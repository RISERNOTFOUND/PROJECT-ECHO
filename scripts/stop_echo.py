"""Request authenticated graceful shutdown over locally trusted HTTPS."""
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import URLError, HTTPError
import json, socket, ssl, time
from cryptography import x509
from cryptography.hazmat.primitives import serialization

ROOT=Path(__file__).resolve().parents[1]
TMP=ROOT/".tmp"
token_file=TMP/"control.token"; runtime_file=TMP/"server.json"
if not token_file.exists() or not runtime_file.exists():
    print("No active Project Echo runtime was found."); raise SystemExit(0)
runtime=json.loads(runtime_file.read_text(encoding="utf-8"))
url=f"https://{runtime['host']}:{runtime['https_port']}/api/app/shutdown"
ca_der=(ROOT/"config"/"echo-root-ca.cer").read_bytes()
ca_pem=x509.load_der_x509_certificate(ca_der).public_bytes(serialization.Encoding.PEM).decode("ascii")
context=ssl.create_default_context(cadata=ca_pem)
try:
    req=Request(url,data=b"{}",method="POST",headers={"X-Echo-Stop":token_file.read_text(encoding="ascii"),"Content-Type":"application/json"})
    with urlopen(req,timeout=4,context=context) as response: print(response.read().decode("utf-8"))
except (URLError,HTTPError,OSError) as exc:
    print(f"Could not request graceful shutdown: {exc}"); raise SystemExit(1)
deadline=time.monotonic()+25
while time.monotonic()<deadline:
    try:
        with socket.create_connection((runtime["host"],runtime["https_port"]),timeout=.25): pass
    except OSError:
        print("Project Echo stopped; graceful cleanup completed."); raise SystemExit(0)
    time.sleep(.25)
print("Shutdown was requested, but the HTTPS port is still accepting connections."); raise SystemExit(1)
