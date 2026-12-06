"""Keep generated URLs on the public origin when running behind a proxy.

A reverse proxy forwards requests to the API with its own upstream ``Host``
header (e.g. ``127.0.0.1:8010``). FastAPI embeds that host in absolute URLs it
generates — most visibly the trailing-slash redirect — so a browser following
the redirect is sent to an address it cannot reach. That breaks the app when it
is served behind Next.js rewrites, Cloudflare Tunnel or any other proxy.

Honouring ``X-Forwarded-Host`` / ``X-Forwarded-Proto`` keeps those URLs on the
public origin. The values only shape the request's base URL; they never grant
access, so a spoofed header can at most alter the origin used in generated
links.
"""

from __future__ import annotations

from starlette.types import ASGIApp, Receive, Scope, Send

_HOST_HEADER = b"host"
_FORWARDED_HOST = b"x-forwarded-host"
_FORWARDED_PROTO = b"x-forwarded-proto"


class ForwardedHeadersMiddleware:
    """ASGI middleware: adopt proxy-supplied host and scheme."""

    def __init__(self, app: ASGIApp) -> None:
        self.app = app

    async def __call__(self, scope: Scope, receive: Receive, send: Send) -> None:
        if scope["type"] in ("http", "websocket"):
            self._apply(scope)
        await self.app(scope, receive, send)

    @staticmethod
    def _apply(scope: Scope) -> None:
        headers = scope.get("headers") or []
        forwarded: dict[bytes, bytes] = {}
        for key, value in headers:
            forwarded.setdefault(key.lower(), value)

        proto = forwarded.get(_FORWARDED_PROTO, b"").strip().lower()
        if proto in (b"http", b"https"):
            scope["scheme"] = proto.decode()

        raw_host = forwarded.get(_FORWARDED_HOST, b"").decode("latin-1")
        # Proxies may append a hop list ("public.example, internal:3000").
        host = raw_host.split(",")[0].strip()
        if not host:
            return

        scope["headers"] = [
            (key, value) for key, value in headers if key.lower() != _HOST_HEADER
        ] + [(_HOST_HEADER, host.encode("latin-1"))]
