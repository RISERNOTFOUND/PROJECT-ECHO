# Third-party packages

Echo's screens use browser features and code written for this project. The UI research repos listed in `DESIGN_RESEARCH.md` informed design choices, but their source files and assets are not copied into Echo.

The Python packages below are installed separately by pip. The pinned versions and transitive dependencies are listed in `backend/requirements-lock.txt`. Their license identifiers were checked from the installed package metadata. The core packages use MIT, BSD, Apache, MIT-CMU or dual Apache/BSD licenses. `certifi` is MPL-2.0; its package remains a separate dependency and is not copied into Echo's source. If you later bundle wheels into an installer, include each package's license and notices too.

| Package | Version in lock | License | Used for |
|---|---:|---|---|
| annotated-doc | 0.0.7 | MIT | FastAPI documentation metadata |
| annotated-types | 0.8.0 | MIT | Pydantic type annotations |
| anyio | 4.16.0 | MIT | Async runtime support |
| certifi | 2026.11.20 | MPL-2.0 | CA bundle for HTTP clients |
| cffi | 2.1.1 | MIT-0 | Native extension interface |
| click | 8.5.1 | BSD-3-Clause | Uvicorn command-line dependency |
| cryptography | 46.0.7 | Apache-2.0 OR BSD-3-Clause | Local HTTPS certificates and password hashing support |
| FastAPI | 0.165.2 | MIT | Web API framework |
| h11 | 0.16.0 | MIT | HTTP/1.1 protocol support |
| httpcore | 1.0.9 | BSD-3-Clause | HTTPX transport |
| httptools | 0.9.0 | MIT | Uvicorn HTTP parser |
| HTTPX | 0.29.0 | BSD-3-Clause | LM Studio API client |
| idna | 3.21 | BSD-3-Clause | Internationalized hostnames |
| opentelemetry-api | 1.46.1 | Apache-2.0 | Optional telemetry API dependency |
| Pillow | 12.3.0 | MIT-CMU | Image validation |
| pycparser | 3.12 | BSD-3-Clause | CFFI dependency |
| Pydantic | 2.14.4 | MIT | Request validation |
| pydantic-core | 2.50.5 | MIT | Pydantic validation engine |
| python-dotenv | 1.2.4 | BSD-3-Clause | Uvicorn environment-file support |
| python-multipart | 0.0.34 | Apache-2.0 | Image upload parsing |
| PyYAML | 6.0.4 | MIT | Uvicorn optional configuration dependency |
| Starlette | 1.10.0 | BSD-3-Clause | FastAPI ASGI foundation |
| typing-inspection | 0.4.5 | MIT | Type metadata support |
| typing_extensions | 4.16.0 | PSF-2.0 | Backported typing features |
| Uvicorn | 0.55.0 | BSD-3-Clause | ASGI server |
| watchfiles | 1.3.0 | MIT | Uvicorn reload support |
| websockets | 17.4 | BSD-3-Clause | Uvicorn WebSocket support |

The project itself is offered under the MIT License in `LICENSE`. That license does not cover these packages, LM Studio, or any model weights. Check a package's current license again when changing its version. See the upstream licenses for [FastAPI](https://github.com/fastapi/fastapi/blob/master/LICENSE), [Uvicorn](https://github.com/encode/uvicorn/blob/master/LICENSE.md), [HTTPX](https://github.com/encode/httpx/blob/master/LICENSE.md), [Pillow](https://github.com/python-pillow/Pillow/blob/main/LICENSE), [python-multipart](https://github.com/Kludex/python-multipart/blob/main/LICENSE.txt), and [cryptography](https://github.com/pyca/cryptography).
