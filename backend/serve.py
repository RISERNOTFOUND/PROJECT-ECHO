"""Serve Echo on the selected private Wi-Fi address with local HTTPS."""
from __future__ import annotations
import asyncio, ipaddress, json, os, plistlib, secrets, socket, threading, uuid
from datetime import datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import uvicorn
from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

ROOT=Path(__file__).resolve().parents[1]
TMP=ROOT/".tmp"; TMP.mkdir(exist_ok=True)
CONFIG=ROOT/"config"; CONFIG.mkdir(exist_ok=True)
TLS=TMP/"tls"; TLS.mkdir(exist_ok=True)
PORT=int(os.getenv("ECHO_PORT","8443")); CERT_PORT=int(os.getenv("ECHO_CERT_PORT","8000"))

def find_lan_ip() -> str:
    candidates=[os.getenv("ECHO_LAN_IP","").strip()] if os.getenv("ECHO_LAN_IP") else []
    try:
        with socket.socket(socket.AF_INET,socket.SOCK_DGRAM) as sock:
            sock.connect(("192.0.2.1",9)); candidates.append(sock.getsockname()[0])
    except OSError: pass
    try: candidates.extend(socket.gethostbyname_ex(socket.gethostname())[2])
    except OSError: pass
    for value in candidates:
        try:
            ip=ipaddress.ip_address(value)
            if isinstance(ip,ipaddress.IPv4Address) and ip.is_private and not ip.is_loopback and not ip.is_link_local:
                return str(ip)
        except ValueError: continue
    raise RuntimeError("Could not find a private IPv4 address. Connect this PC to Wi-Fi or set ECHO_LAN_IP before start_echo.bat.")

def ensure_certificates(lan_ip: str) -> tuple[Path,Path,Path]:
    ca_key_path=CONFIG/"echo-root-ca-key.pem"; ca_cert_path=CONFIG/"echo-root-ca.cer"
    try:
        ca_key=serialization.load_pem_private_key(ca_key_path.read_bytes(),password=None)
        ca_cert=x509.load_pem_x509_certificate(ca_cert_path.read_bytes())
        ca_cert.extensions.get_extension_for_class(x509.AuthorityKeyIdentifier)
    except (OSError,ValueError,x509.ExtensionNotFound):
        ca_key=rsa.generate_private_key(public_exponent=65537,key_size=3072)
        subject=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,"Project Echo Local Root CA")]); now=datetime.now(timezone.utc)
        ca_cert=(x509.CertificateBuilder().subject_name(subject).issuer_name(subject).public_key(ca_key.public_key())
            .serial_number(x509.random_serial_number()).not_valid_before(now-timedelta(minutes=2)).not_valid_after(now+timedelta(days=3650))
            .add_extension(x509.BasicConstraints(ca=True,path_length=0),critical=True)
            .add_extension(x509.SubjectKeyIdentifier.from_public_key(ca_key.public_key()),critical=False)
            .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(ca_key.public_key()),critical=False)
            .add_extension(x509.KeyUsage(digital_signature=False,content_commitment=False,key_encipherment=False,data_encipherment=False,
                key_agreement=False,key_cert_sign=True,crl_sign=True,encipher_only=False,decipher_only=False),critical=True).sign(ca_key,hashes.SHA256()))
        ca_key_path.write_bytes(ca_key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
        ca_cert_path.write_bytes(ca_cert.public_bytes(serialization.Encoding.DER))
    leaf_key=rsa.generate_private_key(public_exponent=65537,key_size=2048)
    subject=x509.Name([x509.NameAttribute(NameOID.COMMON_NAME,lan_ip)]); now=datetime.now(timezone.utc)
    leaf=(x509.CertificateBuilder().subject_name(subject).issuer_name(ca_cert.subject).public_key(leaf_key.public_key())
        .serial_number(x509.random_serial_number()).not_valid_before(now-timedelta(minutes=2)).not_valid_after(now+timedelta(days=30))
        .add_extension(x509.BasicConstraints(ca=False,path_length=None),critical=True)
        .add_extension(x509.SubjectAlternativeName([x509.IPAddress(ipaddress.ip_address(lan_ip))]),critical=False)
        .add_extension(x509.AuthorityKeyIdentifier.from_issuer_public_key(ca_key.public_key()),critical=False)
        .add_extension(x509.SubjectKeyIdentifier.from_public_key(leaf_key.public_key()),critical=False)
        .add_extension(x509.ExtendedKeyUsage([x509.oid.ExtendedKeyUsageOID.SERVER_AUTH]),critical=False).sign(ca_key,hashes.SHA256()))
    key_path=TLS/"server-key.pem"; cert_path=TLS/"server-cert.pem"
    key_path.write_bytes(leaf_key.private_bytes(serialization.Encoding.PEM,serialization.PrivateFormat.PKCS8,serialization.NoEncryption()))
    cert_path.write_bytes(leaf.public_bytes(serialization.Encoding.PEM))
    return ca_cert_path,cert_path,key_path

lan_ip=find_lan_ip(); ca_path,cert_path,key_path=ensure_certificates(lan_ip)
os.environ["ECHO_LAN_IP"]=lan_ip; os.environ["ECHO_COOKIE_SECURE"]="1"
PORT=int(os.getenv("ECHO_PORT","8443")); CERT_PORT=int(os.getenv("ECHO_CERT_PORT","8000"))
token=secrets.token_urlsafe(32); token_file=TMP/"control.token"; token_file.write_text(token,encoding="ascii")
runtime_file=TMP/"server.json"; runtime_file.write_text(json.dumps({"host":lan_ip,"https_port":PORT,"cert_port":CERT_PORT}),encoding="utf-8")
os.environ["ECHO_CONTROL_TOKEN"]=token
from backend.main import app

class CertificateOnlyHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        if self.path=="/echo-root-ca.mobileconfig":
            profile={"PayloadContent":[{"PayloadContent":ca_path.read_bytes(),"PayloadDescription":"Adds the local Project Echo certificate authority.",
                "PayloadDisplayName":"Project Echo Local Root CA","PayloadIdentifier":"local.projectecho.rootca",
                "PayloadType":"com.apple.security.root","PayloadUUID":str(uuid.uuid4()),"PayloadVersion":1}],
                "PayloadDescription":"Trust the local HTTPS certificate used by Project Echo on your Wi-Fi.",
                "PayloadDisplayName":"Project Echo Local Root CA","PayloadIdentifier":"local.projectecho.ca.profile",
                "PayloadOrganization":"Project Echo","PayloadRemovalDisallowed":False,
                "PayloadType":"Configuration","PayloadUUID":str(uuid.uuid4()),"PayloadVersion":1}
            data=plistlib.dumps(profile,fmt=plistlib.FMT_XML,sort_keys=False)
            self.send_response(200); self.send_header("Content-Type","application/x-apple-aspen-config")
            self.send_header("Content-Disposition","attachment; filename=echo-root-ca.mobileconfig"); self.send_header("Content-Length",str(len(data)))
            self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(data)
            return
        if self.path=="/echo-root-ca.cer":
            data=ca_path.read_bytes(); self.send_response(200); self.send_header("Content-Type","application/x-x509-ca-cert")
            self.send_header("Content-Disposition","attachment; filename=echo-root-ca.cer"); self.send_header("Content-Length",str(len(data)))
            self.send_header("Cache-Control","no-store"); self.end_headers(); self.wfile.write(data)
        elif self.path=="/":
            self.send_response(302); self.send_header("Location",f"https://{lan_ip}:{PORT}/"); self.end_headers()
        else: self.send_error(404)
    def log_message(self,*_): pass

cert_server=ThreadingHTTPServer((lan_ip,CERT_PORT),CertificateOnlyHandler)
threading.Thread(target=cert_server.serve_forever,daemon=True).start()

async def run():
    server=uvicorn.Server(uvicorn.Config(app,host=lan_ip,port=PORT,ssl_certfile=str(cert_path),ssl_keyfile=str(key_path),access_log=False,server_header=False))
    app.state.uvicorn_server=server
    await server.serve()

print(f"Project Echo HTTPS: https://{lan_ip}:{PORT}/",flush=True)
print(f"First install on iPhone: http://{lan_ip}:{CERT_PORT}/echo-root-ca.mobileconfig",flush=True)
print("Install the certificate profile, then enable full trust in Settings > General > About > Certificate Trust Settings.",flush=True)
try: asyncio.run(run())
finally:
    cert_server.shutdown(); cert_server.server_close()
    for path in (token_file,runtime_file,cert_path,key_path):
        try: path.unlink(missing_ok=True)
        except OSError: pass
