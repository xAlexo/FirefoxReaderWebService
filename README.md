# FirefoxReaderWebService

FastAPI web service that uses headless Camoucat (formerly Camoufox) — an anti-detect Firefox fork (via Playwright) — to scrape web pages through a reader-style parser or as raw HTML. Runs inside Docker with Tor for anonymity.

## Endpoints

| Endpoint | Description |
|---|---|
| `GET /?url=<url>` | Reader mode — returns `{title, html}` parsed via Readability.js |
| `GET /html?url=<url>` | Raw HTML — returns `{title, html}` without reader parsing |
| `GET /ping` | Health check — opens example.com via Firefox, returns `{status: ok/error}` |

Page fetches run on a pool of persistent browsers (`BROWSER_POOL_SIZE`, default `3`): each browser is recycled after 200 handled requests or an operational browser error, and gets a fresh page per request. When every browser is busy, up to `BROWSER_QUEUE_SIZE` requests (default `3`) may wait; a request that waits longer than 30 seconds returns `503` with `Retry-After: 30`.

## Temporary Workspace and Cleanup

Each service process creates an owned workspace at `<system temp>/firefox-reader/<pid>-<random>/`, sets `TMPDIR` to it, and holds an exclusive lock on its owner marker. Playwright profile and artifact directories for new browser launches stay inside that workspace. Each browser's artifact directory is removed after the browser closes or its launch fails.

At startup and every 15 minutes, the service removes stale `playwright_firefoxdev_profile-*` and `playwright-artifacts-*` directories older than 1 hour, including legacy directories directly in the system temporary root. Active browser profiles, active worker artifact directories, and locked workspaces are preserved. Cleanup does not follow symlinks, logs failures without stopping the service, and removes the workspace on graceful shutdown.

## Docker

```bash
docker build -t firefox-reader-web-service .
docker run -e SENTRY_DSN=<dsn> -p 8095:8095 firefox-reader-web-service
```

Published to `ghcr.io/xalexo/firefoxreaderwebservice:latest` on every release tag.

## Tor Configuration

The service runs Tor inside the container (not a sidecar). Firefox always routes through the local Tor SOCKS5 proxy (`127.0.0.1:9050`). Tor's own OR-connections can optionally bootstrap through an external SOCKS5 proxy via `PROXIES`.

| Variable | Description | Default |
|---|---|---|
| `SENTRY_DSN` | Sentry DSN for error tracking | — |
| `BROWSER_POOL_SIZE` | Number of persistent browsers serving requests | `3` |
| `BROWSER_QUEUE_SIZE` | Requests allowed to wait while every browser is busy | `3` |
| `TOR_PROXY` | Local Tor SOCKS5 — proxy for all Firefox requests | `socks5h://127.0.0.1:9050` |
| `PROXIES` | External SOCKS5 (comma-separated, round-robin). Used for Tor bootstrap (`Socks5Proxy` in torrc) | — |
| `PROXY_WHITELIST_HOSTS` | Hosts (comma-separated) routed through `PROXIES` instead of `TOR_PROXY` | — |
| `REQUIRE_PROXY` | `1` = every request must go through a proxy, else `NoProxyError` | `1` |
| `USE_BRIDGES` | `1` = enable obfs4 Tor bridges | `0` |
| `TOR_BRIDGE_1`..`TOR_BRIDGE_10` | obfs4 bridge lines: `obfs4 <ip>:<port> <fingerprint> cert=<cert> iat-mode=0` | — |
| `BOOTSTRAP_TIMEOUT_SECONDS` | Tor bootstrap timeout | `120` |

### Minimal deployment

```env
SENTRY_DSN=https://your-dsn@host/1
PROXIES=socks5h://external-proxy:1080
```

### With Tor bridges (censored networks)

```env
USE_BRIDGES=1
TOR_BRIDGE_1=obfs4 1.2.3.4:443 <fingerprint> cert=<cert> iat-mode=0
```

## Development

```bash
uv sync --no-dev
uv run uvicorn reader_web_service:app --host 0.0.0.0 --port 8095
```

Requires the Camoucat browser binary: `uv run python -m camoucat fetch`. The Docker image handles this automatically.
