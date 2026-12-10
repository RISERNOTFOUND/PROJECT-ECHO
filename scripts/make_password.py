"""Create or reset the project-local ignored .env password hash."""
import base64, getpass, hashlib, secrets, sys
from pathlib import Path
root=Path(__file__).resolve().parents[1]
target=root/".env"
existing=target.read_text(encoding="utf-8").splitlines() if target.exists() else []
reset="--reset" in sys.argv[1:]
if any(line.split("=",1)[0].strip()=="ECHO_PASSWORD_HASH" for line in existing) and not reset:
    print("A password hash is already configured in this project. Use reset_password.bat to replace it.")
    raise SystemExit(0)
password=getpass.getpass("Choose a Project Echo password (12+ characters): ")
confirm=getpass.getpass("Enter it again: ")
if len(password)<12 or password!=confirm:
    print("Passwords must match and be at least 12 characters.")
    raise SystemExit(1)
salt=secrets.token_bytes(16)
derived=hashlib.scrypt(password.encode(),salt=salt,n=32768,r=8,p=1,dklen=32,maxmem=128*1024*1024)
encoded=lambda value:base64.urlsafe_b64encode(value).decode()
hash_value=f"scrypt$32768${encoded(salt)}${encoded(derived)}"
kept=[]; inserted=False
for line in existing:
    if line.split("=",1)[0].strip()=="ECHO_PASSWORD_HASH":
        if not inserted: kept.append("ECHO_PASSWORD_HASH="+hash_value); inserted=True
    else: kept.append(line)
if not inserted: kept.append("ECHO_PASSWORD_HASH="+hash_value)
if not any(line.startswith("LM_STUDIO_BASE_URL=") for line in kept): kept.append("LM_STUDIO_BASE_URL=http://127.0.0.1:1234/v1")
if not any(line.startswith("ECHO_SESSION_TTL_SECONDS=") for line in kept): kept.append("ECHO_SESSION_TTL_SECONDS=28800")
if not any(line.startswith("ECHO_COOKIE_SECURE=") for line in kept): kept.append("ECHO_COOKIE_SECURE=0")
target.write_text("\n".join(kept)+"\n",encoding="utf-8")
print("Local password hash reset in .env (plaintext not saved)." if reset else "Local password configuration created in .env (excluded from Git).")
