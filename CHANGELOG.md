# CHANGELOG


## v0.14.1 (2026-12-28)

### Bug Fixes

- Migrate from camoufox to pinned camoucat
  ([#20](https://github.com/xAlexo/FirefoxReaderWebService/pull/20),
  [`75fb0eb`](https://github.com/xAlexo/FirefoxReaderWebService/commit/75fb0ebe4beac119e067dbb24c962c8ba33bf358))

Camoufox 0.5.6 expects camoufox-bin but current browser releases ship camoucat-bin, so every request
  failed with CamoufoxNotInstalled. Migrate to camoucat==0.5.12, which pins browser beta.48 and
  expects its renamed binary. Pin base images and uv in Dockerfile, verify launch_path at build
  time, and disable vendor telemetry.


## v0.14.0 (2026-12-22)

### Features

- Cleanup stale Playwright temp profiles (OpenSpec pilot for #655)
  ([#19](https://github.com/xAlexo/FirefoxReaderWebService/pull/19),
  [`1d64e13`](https://github.com/xAlexo/FirefoxReaderWebService/commit/1d64e1380fad3f6135bc7c5555bf30b79959c9f0))

* chore: init openspec pilot

* chore: add openspec project context

* feat: cleanup stale Playwright temp profiles (OpenSpec pilot)

* style: pin ruff format to single quotes and restore quote style

---------

Co-authored-by: agent <agent@local>


## v0.13.2 (2026-11-11)

### Bug Fixes

- Read browser queue depth from BROWSER_QUEUE_SIZE
  ([#18](https://github.com/xAlexo/FirefoxReaderWebService/pull/18),
  [`9389df3`](https://github.com/xAlexo/FirefoxReaderWebService/commit/9389df3f905942ad06ab9a6fb399252a7662b592))

The waiting queue was a module constant, so BROWSER_QUEUE_SIZE in the deployment environment was
  silently ignored and the pool still rejected the seventh concurrent request. Resolve it the same
  way as BROWSER_POOL_SIZE, reject non-positive values, and document the knob.

Add a codespell ignore for readBy.lin, a real Camoufox key path.

### Build System

- **docker**: Drop non-Linux camoufox font groups
  ([#17](https://github.com/xAlexo/FirefoxReaderWebService/pull/17),
  [`6b48494`](https://github.com/xAlexo/FirefoxReaderWebService/commit/6b48494b31c5104b0d0814bcfa3a3ea72b89f0e7))

Pin the claimed browser OS to Linux and delete the macOS/Windows font groups from the image. Shrinks
  the image from 3.28GB to 2.08GB.

### Chores

- **deps**: Bump urllib3 from 2.7.0 to 2.8.0
  ([#14](https://github.com/xAlexo/FirefoxReaderWebService/pull/14),
  [`1f91f92`](https://github.com/xAlexo/FirefoxReaderWebService/commit/1f91f92f4972ab69a6532614149e71c5e85729a3))

Bumps [urllib3](https://github.com/urllib3/urllib3) from 2.7.0 to 2.8.0. - [Release
  notes](https://github.com/urllib3/urllib3/releases) -
  [Changelog](https://github.com/urllib3/urllib3/blob/main/CHANGES.rst) -
  [Commits](https://github.com/urllib3/urllib3/compare/2.7.0...2.8.0)

--- updated-dependencies: - dependency-name: urllib3 dependency-version: 2.8.0

dependency-type: indirect ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

- **deps-dev**: Bump pytest from 8.4.2 to 9.0.3
  ([#15](https://github.com/xAlexo/FirefoxReaderWebService/pull/15),
  [`4e998b0`](https://github.com/xAlexo/FirefoxReaderWebService/commit/4e998b05c370eadada58ef530af3094d56685336))

Bumps [pytest](https://github.com/pytest-dev/pytest) from 8.4.2 to 9.0.3. - [Release
  notes](https://github.com/pytest-dev/pytest/releases) -
  [Changelog](https://github.com/pytest-dev/pytest/blob/main/CHANGELOG.rst) -
  [Commits](https://github.com/pytest-dev/pytest/compare/8.4.2...9.0.3)

--- updated-dependencies: - dependency-name: pytest dependency-version: 9.0.3

dependency-type: direct:development ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>


## v0.13.1 (2026-11-04)

### Bug Fixes

- Protect main and preserve pre-push hooks
  ([#16](https://github.com/xAlexo/FirefoxReaderWebService/pull/16),
  [`c3f1ce6`](https://github.com/xAlexo/FirefoxReaderWebService/commit/c3f1ce661ebd7101132c95d4195fe9cae71cd9fa))

* chore: add require-current-main pre-push hook

* fix: check every branch update before push

* fix: resolve origin main unambiguously

* fix: protect main and preserve pre-push hooks

### Chores

- Enforce LF line endings ([#11](https://github.com/xAlexo/FirefoxReaderWebService/pull/11),
  [`fbfe157`](https://github.com/xAlexo/FirefoxReaderWebService/commit/fbfe157618ee714ed546587f0d13a707c9ff8f26))

- **deps**: Bump certifi from 2026.7.22 to 2026.10.18
  ([#13](https://github.com/xAlexo/FirefoxReaderWebService/pull/13),
  [`0aa2d5a`](https://github.com/xAlexo/FirefoxReaderWebService/commit/0aa2d5a2205cc6dd4edbab553dcf82c1a8d8c1b6))

Bumps [certifi](https://github.com/certifi/python-certifi) from 2026.7.22 to 2026.10.18. -
  [Commits](https://github.com/certifi/python-certifi/compare/2026.07.22...2026.10.18)

--- updated-dependencies: - dependency-name: certifi dependency-version: 2026.10.18

dependency-type: indirect ...

Signed-off-by: dependabot[bot] <support@github.com>

Co-authored-by: dependabot[bot] <49699333+dependabot[bot]@users.noreply.github.com>

### Continuous Integration

- Serialize release workflow publishing
  ([#12](https://github.com/xAlexo/FirefoxReaderWebService/pull/12),
  [`3ba33a0`](https://github.com/xAlexo/FirefoxReaderWebService/commit/3ba33a0c5214cb0bf01fd7bd21202d5ca833f997))

* chore: ignore local and generated files

* ci: split firefox-reader release workflow into release and publish

* ci: serialize release workflow publishing


## v0.13.0 (2026-10-24)

### Chores

- Require approval for Firefox Reader Dokploy deployment
  ([`afbf493`](https://github.com/xAlexo/FirefoxReaderWebService/commit/afbf4930d77d219bcc79078c028362f318c47d71))

### Features

- Reuse Camoufox browsers in bounded pool
  ([#10](https://github.com/xAlexo/FirefoxReaderWebService/pull/10),
  [`f2328d7`](https://github.com/xAlexo/FirefoxReaderWebService/commit/f2328d7550667866fb9eb39a3a03c3dc46659a53))

* docs: specify persistent browser pool

* refactor: extract reusable browser page reader

* feat: reuse Camoufox browsers in bounded pool

* fix: keep browser pool shutdown off the event loop

* feat: serve endpoints through persistent browser pool

* fix: keep page-close errors from masking request outcomes

Guard page.close() in read_with_browser's finally so a cleanup failure logs instead of replacing a
  successful result or the navigation error the pool retries on. Set .env.example
  BROWSER_POOL_SIZE=1 for the declared 1 GiB Compose profile (runtime default stays 3) with RSS
  guidance, fix the README browser-lifetime wording (recycle after 200 jobs or an operational
  error), and record the ruling in the plan's Task 3 step.


## v0.12.10 (2026-10-14)

### Bug Fixes

- Deploy Firefox Reader through Dokploy
  ([`0134de7`](https://github.com/xAlexo/FirefoxReaderWebService/commit/0134de77ebd6da485845cd01402870c4440f1e69))


## v0.12.9 (2026-10-13)

### Bug Fixes

- Cap concurrent browser launches ([#9](https://github.com/xAlexo/FirefoxReaderWebService/pull/9),
  [`4926a2d`](https://github.com/xAlexo/FirefoxReaderWebService/commit/4926a2d91b35cd819989099b25f09f36fa1b3293))


## v0.12.8 (2026-09-24)

### Bug Fixes

- Normalise socks5h scheme to socks5 for Playwright proxy
  ([`1130b59`](https://github.com/xAlexo/FirefoxReaderWebService/commit/1130b59ff1f3c6cf714888b1f1583298e81e7412))

TOR_PROXY defaults to 'socks5h://127.0.0.1:9050', but socks5h is not a Playwright proxy scheme.
  Firefox's Juggler driver (toJugglerProxyOptions) matches only socks4:/socks5:/http:/https: and
  silently falls back to an HTTP proxy for unknown schemes — so Firefox sent HTTP CONNECT to the Tor
  SOCKS port, and Tor logged 'Socks version 67 not recognized' (67 = ASCII 'C' from 'CONNECT') on
  every request.

Normalise socks5h -> socks5 in _build_camoufox_kwargs. The remote-DNS semantics of the 'h' suffix
  are preserved via the existing network.proxy.socks_remote_dns Firefox pref.

The failure never reached Sentry by design: it surfaced inside the browser as
  about:neterror/timeout, which the operational-exceptions filter retries silently instead of
  capturing.


## v0.12.7 (2026-09-23)

### Bug Fixes

- Replace Selenium/geckodriver with Camoufox
  ([`9c0f443`](https://github.com/xAlexo/FirefoxReaderWebService/commit/9c0f443b3793fbcb828972ec919b7d72038f8c3d))

geckodriver session creation hung at TLS handshake through the Tor SOCKS5 proxy: ReadTimeoutError at
  120s, then the SIGTERM shutdown timed out after 60s and left ConnectionResetError in the logs
  (Bugsink FIREFOX_READER_WEB_SERVICE-1, -2, -3 — 90 events). Selenium's geckodriver transport has
  no way to bound new-session time through a SOCKS proxy.

Camoufox (Playwright-based Firefox) launches through the same SOCKS5 Tor proxy with a 30s navigation
  ceiling, per-attempt retries, and a context manager that guarantees browser teardown. geckodriver
  and the hand-built Firefox are removed from the Dockerfile; tests rewritten (32 passing).


## v0.12.6 (2026-08-25)

### Bug Fixes

- Retry webdriver.Firefox() constructor failures as operational
  ([`5ac9753`](https://github.com/xAlexo/FirefoxReaderWebService/commit/5ac9753d90c362c2900af11a30eae2a422c0a589))

The constructor sat outside the try/except _OPERATIONAL_EXCEPTIONS block, so a transient
  WebDriverException during session creation (e.g. 'Failed to decode response from marionette' —
  geckodriver/Firefox startup race) escaped the retry loop, hit the caller as a 500, and was
  captured to Sentry as a bug. Moved the constructor + set_page_load_timeout inside the try block
  and guarded finally:browser.quit() for the constructor-raises path. Same operational class as a
  page-load timeout — retry on a fresh browser, no Sentry.

Bugsink FIREFOX_READER_WEB_SERVICE-8.


## v0.12.5 (2026-08-24)

### Bug Fixes

- Treat WebDriverException from target navigation as operational
  ([`01ff512`](https://github.com/xAlexo/FirefoxReaderWebService/commit/01ff512c302882fd947eac47cf06c5e85a3814f4))

When the Tor node is unreachable, Firefox loads about:neterror and Selenium raises
  WebDriverException from the *target* browser.get(url) (not just the warm-up). That escaped
  _OPERATIONAL_EXCEPTIONS, hit Sentry as a bug, and aborted on the first attempt without retrying —
  even though it is the same operational class as TimeoutException (transient network failure, worth
  a fresh browser).

Added WebDriverException to _OPERATIONAL_EXCEPTIONS so target-navigation failures retry up to
  MAX_ATTEMPTS and do not spam Sentry. Test S10 added
  (test_target_webdriver_exception_retries_no_sentry) — RED→GREEN, 30/30 pass.


## v0.12.4 (2026-08-24)

### Bug Fixes

- Catch WebDriverException in warm-up navigation to survive unreachable IPs
  ([`fbb0195`](https://github.com/xAlexo/FirefoxReaderWebService/commit/fbb0195cae3090c902b1b76969e489cf4f4bbb4e))

Warm-up browser.get(http://<resolved-ip>/) raised WebDriverException (Firefox
  about:neterror?e=connectionFailure) when the resolved IP was unreachable through Tor. The warm-up
  except clause only caught OSError, so the WebDriverException escaped to the outer except
  Exception, hit Sentry, and aborted the request — even though the target URL loads through Tor
  regardless of warm-up outcome.

Broadened the warm-up except to (OSError, WebDriverException) and added test S9
  (test_warmup_navigation_failure_skips_warmup_no_sentry) — RED→GREEN.

Bugsink FIREFOX_READER_WEB_SERVICE-6.


## v0.12.3 (2026-08-23)

### Bug Fixes

- Make warm-up DNS lookup best-effort to survive host DNS failures
  ([`b3ce079`](https://github.com/xAlexo/FirefoxReaderWebService/commit/b3ce0794cc29f5127e4e487a16cafc50589f664f))

socket.gethostbyname('ifconfig.me') runs on the host (outside Tor) and can fail with gaierror when
  the container DNS is wedged. The gaierror escaped _OPERATIONAL_EXCEPTIONS (Selenium-only), hit
  Sentry, and aborted the request without retry. The warm-up is a workaround, not load-bearing — the
  target URL loads through Tor regardless.

Wrap the warm-up DNS lookup + warm-up browser.get in try/except OSError (covers gaierror); on
  failure, log and proceed to the target URL.

Bugsink FIREFOX_READER_WEB_SERVICE-5


## v0.12.2 (2026-08-20)

### Bug Fixes

- Normalise schemeless URLs and use browser.title for titleless pages
  ([`809cacc`](https://github.com/xAlexo/FirefoxReaderWebService/commit/809cacc26bf81a9dec9aefe4a7a9bd44ebdb98a5))

Bugsink FIREFOX_READER_WEB_SERVICE-3: browser.get(2ip.ru) raised InvalidArgumentException — now
  prepend http:// when no scheme present.

Bugsink FIREFOX_READER_WEB_SERVICE-4: find_element(By.TAG_NAME,'title') raised
  NoSuchElementException on titleless pages — now use browser.title (Selenium native, returns ''
  instead of raising).

Regression tests: test_schemeless_url_normalised_to_http (S6),
  test_missing_title_returns_empty_no_sentry (S7). Both RED->GREEN.


## v0.12.1 (2026-08-20)

### Bug Fixes

- Use ip.me instead of ifconfig.me for /ip endpoint
  ([`1a1c41e`](https://github.com/xAlexo/FirefoxReaderWebService/commit/1a1c41e3e4f6d3bc8f2b86c1868cd174f825d628))

ifconfig.me returns 403 through Tor. ip.me works and embeds IP in <input name="ip" value="x.x.x.x">.
  Parse with regex.

Ultraworked with [Sisyphus](https://github.com/code-yeongyu/oh-my-openagent)

Co-authored-by: Sisyphus <clio-agent@sisyphuslabs.ai>


## v0.12.0 (2026-08-20)

### Features

- Add /ip endpoint to show Firefox exit IP through Tor
  ([`9a4c9c0`](https://github.com/xAlexo/FirefoxReaderWebService/commit/9a4c9c02df2b324c15f9393e24c254b58f0a00a2))

GET /ip opens http://ifconfig.me/ via Firefox (through Tor proxy) and returns {"ip": "x.x.x.x"}.
  Useful to verify the proxy chain is working.

Ultraworked with [Sisyphus](https://github.com/code-yeongyu/oh-my-openagent)

Co-authored-by: Sisyphus <clio-agent@sisyphuslabs.ai>


## v0.11.1 (2026-08-20)

### Bug Fixes

- Add xz-utils to runtime stage for Firefox tar.xz extraction
  ([`274d0f0`](https://github.com/xAlexo/FirefoxReaderWebService/commit/274d0f041631dc7441713ce959353f5d9394cfe9))

python:3.13-slim does not include xz-utils; tar xJf fails with "xz: Cannot exec". The full
  python:3.13 image had it preinstalled.

Ultraworked with [Sisyphus](https://github.com/code-yeongyu/oh-my-openagent)

Co-authored-by: Sisyphus <clio-agent@sisyphuslabs.ai>


## v0.11.0 (2026-08-20)

### Documentation

- Add README with Tor configuration and deployment guide
  ([`656751d`](https://github.com/xAlexo/FirefoxReaderWebService/commit/656751d10a42ede8874c4af08060ce42e9439e20))

Ultraworked with [Sisyphus](https://github.com/code-yeongyu/oh-my-openagent)

Co-authored-by: Sisyphus <clio-agent@sisyphuslabs.ai>

### Features

- Add .env.example with Tor proxy configuration template
  ([`3c0e268`](https://github.com/xAlexo/FirefoxReaderWebService/commit/3c0e2685fbef72e77228501d95c116120d001d6c))

Deployment template covering TOR_PROXY, PROXIES, PROXY_WHITELIST_HOSTS, REQUIRE_PROXY, USE_BRIDGES,
  TOR_BRIDGE_1..10, BOOTSTRAP_TIMEOUT_SECONDS.

Ultraworked with [Sisyphus](https://github.com/code-yeongyu/oh-my-openagent)

Co-authored-by: Sisyphus <clio-agent@sisyphuslabs.ai>


## v0.10.1 (2026-08-20)

### Bug Fixes

- Copy README.md to builder stage for hatchling build
  ([`2842242`](https://github.com/xAlexo/FirefoxReaderWebService/commit/284224227c2c8b9945ee0a341b9ed7d95e0733f4))

pyproject.toml declares readme = README.md; hatchling fails with OSError if the file is missing
  during uv sync --frozen --no-dev.

Ultraworked with [Sisyphus](https://github.com/code-yeongyu/oh-my-openagent)

Co-authored-by: Sisyphus <clio-agent@sisyphuslabs.ai>


## v0.10.0 (2026-08-20)

### Features

- Add compose.yaml with Tor proxy environment
  ([`5426161`](https://github.com/xAlexo/FirefoxReaderWebService/commit/542616100b453e1a5f63928e799825defc322c51))

Service with TOR_PROXY (default socks5h://127.0.0.1:9050), PROXIES for Tor bootstrap,
  REQUIRE_PROXY=1 by default, USE_BRIDGES, TOR_BRIDGE_1..10, BOOTSTRAP_TIMEOUT_SECONDS. Port 8095,
  1G RAM limit, logging rotation.

Ultraworked with [Sisyphus](https://github.com/code-yeongyu/oh-my-openagent)

Co-authored-by: Sisyphus <clio-agent@sisyphuslabs.ai>

- Add host-aware proxy router with config and tests
  ([`1417ad6`](https://github.com/xAlexo/FirefoxReaderWebService/commit/1417ad656808f306eda7e5efae07812c354e3ab6))

Ported from TGRSSReaderBot's contrib.proxy_router. Lazy config import allows test-time env
  overrides. REQUIRE_PROXY=1 by default — Firefox always routes through Tor, no direct connections.

Ultraworked with [Sisyphus](https://github.com/code-yeongyu/oh-my-openagent)

Co-authored-by: Sisyphus <clio-agent@sisyphuslabs.ai>

- Add Tor bootstrap entrypoint and torrc
  ([`02bcafd`](https://github.com/xAlexo/FirefoxReaderWebService/commit/02bcafdcbb148f2692a05575b5243d859dd3fb60))

Entrypoint starts Tor in background, blocks until Bootstrapped 100% + nc -z 9050, then launches the
  app. Supports obfs4 bridges via TOR_BRIDGE_1..10 (case-by-index, no eval) and Socks5Proxy from
  first PROXIES entry with self-loop guard. set +e around wait prevents Tor orphan on non-zero app
  exit.

Ultraworked with [Sisyphus](https://github.com/code-yeongyu/oh-my-openagent)

Co-authored-by: Sisyphus <clio-agent@sisyphuslabs.ai>

- Multi-stage Dockerfile with Tor, obfs4proxy, tini
  ([`ed7e4e8`](https://github.com/xAlexo/FirefoxReaderWebService/commit/ed7e4e82eb6edc792eecaa1b4c4e425d6cf00ce4))

Builder stage uses uv sync; runtime stage is python:3.13-slim with
  Firefox+geckodriver+tor+obfs4proxy+tini+netcat-openbsd. ENTRYPOINT is tini+entrypoint.sh, CMD runs
  uvicorn directly from venv (on PATH). .dockerignore excludes tests and caches.

Ultraworked with [Sisyphus](https://github.com/code-yeongyu/oh-my-openagent)

Co-authored-by: Sisyphus <clio-agent@sisyphuslabs.ai>

- Route Firefox through Tor SOCKS5 proxy
  ([`c8512ec`](https://github.com/xAlexo/FirefoxReaderWebService/commit/c8512ecbc941fad690474d7cb7788113a719a75e))

Replace module-level firefox_options with _build_options() that configures Firefox SOCKS5 proxy
  prefs from TOR_PROXY (network.proxy.socks + socks_remote_dns=true for socks5h equivalent). Firefox
  always routes through local Tor (127.0.0.1:9050 by default).

Ultraworked with [Sisyphus](https://github.com/code-yeongyu/oh-my-openagent)

Co-authored-by: Sisyphus <clio-agent@sisyphuslabs.ai>


## v0.9.0 (2026-08-20)

### Features

- Retry operational Selenium failures with fresh browser
  ([`84bdf13`](https://github.com/xAlexo/FirefoxReaderWebService/commit/84bdf13ffc6416bf30f9e10b67ba6673f4432927))

TimeoutException and NoSuchWindowException are transient — a fresh Firefox instance often succeeds.
  read_by_firefox now retries up to MAX_ATTEMPTS=3 times on operational failures, spinning up a new
  browser each attempt. Unexpected exceptions still hit Sentry once and return immediately (no
  retry).

- added MAX_ATTEMPTS constant - wrapped browser lifecycle in for attempt loop - operational except:
  log and continue to next attempt - unexpected except: sentry + return None (no retry) - 2 new
  tests: S4 timeout-then-success, S5 no-such-window-then-success - updated S1/S2: assert retries
  exhausted (quit called per attempt)


## v0.8.5 (2026-08-19)

### Bug Fixes

- Handle Selenium operational failures without Sentry noise
  ([`6f0c4fa`](https://github.com/xAlexo/FirefoxReaderWebService/commit/6f0c4fa8ee0001c6f237b465b3b70760466e5441))

Both Bugsink issues FIREFOX_READER_WEB_SERVICE-1 (ReadTimeoutError from browser.get hanging 120s)
  and -2 (NoSuchWindowException from discarded browsing context) shared one root cause:
  read_by_firefox treated every Selenium failure as a bug via a broad 'except Exception' that
  captured to Sentry, and never set an explicit page-load timeout.

- set_page_load_timeout(30) so slow pages fail fast instead of hanging for the geckodriver
  transport's 120s read timeout - catch TimeoutException + NoSuchWindowException explicitly:
  log+return None without Sentry capture (operational, not a bug) - keep the broad except for
  genuinely unexpected errors (Sentry capture) - pin the new behavior with 3 tests (RED->GREEN),
  regression guard for the unexpected-error path


## v0.8.4 (2026-08-16)

### Bug Fixes

- Trigger release after package deletion
  ([`f3e2cc0`](https://github.com/xAlexo/FirefoxReaderWebService/commit/f3e2cc0d600bca78106f97669c1698a650cb03ba))


## v0.8.3 (2026-08-16)

### Bug Fixes

- Use explicit lowercase image name for ghcr.io push
  ([`e34e374`](https://github.com/xAlexo/FirefoxReaderWebService/commit/e34e374e86cda9b61f5e6cc01f332c82360e7f7c))

github.repository (xAlexo/FirefoxReaderWebService) resolves to mixed-case which ghcr.io normalizes,
  but the existing package was created by a PAT and is not linked to this repo. Explicit lowercase
  matches the existing package name exactly.

### Chores

- Add __pycache__, *.pyc, .omo to .gitignore
  ([`c9a98c4`](https://github.com/xAlexo/FirefoxReaderWebService/commit/c9a98c481bd8d7cc445cbea9620034d786185246))


## v0.8.2 (2026-08-16)

### Bug Fixes

- Make pyroscope optional (Linux-only) and add dev dependencies
  ([`5579f1a`](https://github.com/xAlexo/FirefoxReaderWebService/commit/5579f1a50b6877a55554b788557ba1723687c372))

- pyroscope-io: add sys_platform=='linux' marker (no Windows wheels) - __main__.py: guard pyroscope
  import with try/except ImportError - add pytest + httpx to [dependency-groups] dev - enables local
  development and testing on Windows/macOS

- Reader mode via injected Readability.js instead of about:reader
  ([`a60ee6f`](https://github.com/xAlexo/FirefoxReaderWebService/commit/a60ee6fb521f07fea7f9a3971b9d60422c0b3364))

Firefox 153+ blocks WebDriver navigation to about:reader URLs (UnsupportedOperationError from
  Marionette driver.sys.mjs). Replace direct about:reader?url= navigation with: 1. Navigate to URL
  normally (browser.get) 2. Inject @mozilla/readability.js from CDN 3. Parse DOM with Readability
  (same lib Firefox uses internally)

Same result: {title, content} with <div class='page'> HTML. JS-rendered pages still work — Firefox
  executes JS in step 1.

### Testing

- Add unit tests for all FastAPI endpoints
  ([`17c5207`](https://github.com/xAlexo/FirefoxReaderWebService/commit/17c52075e30cb4567b601de9c9cbfbeeb72d6980))

6 tests covering /, /html, /ping — success and failure paths. Mocks read_by_firefox so no
  Firefox/Selenium needed to run tests. All 6 pass: uv run pytest tests/ -v


## v0.8.1 (2026-08-16)

### Bug Fixes

- Upgrade fastapi 0.111->0.141.1 to fix 7 starlette CVEs
  ([`a8ebd37`](https://github.com/xAlexo/FirefoxReaderWebService/commit/a8ebd37a4c6979fc6b1c7b263d2f21dc189e6255))

Dependabot alerts (all in starlette <1.3.1): - high: DoS via form() limits ignored (CVE in starlette
  >=0.4.1,<1.3.1) - high: SSRF/NTLM credential theft via UNC paths on Windows (<1.1.0) - high: DoS
  via multipart/form-data (<0.40.0) - medium: Host header poisoning -> request.url.path bypass
  (<=1.0.0) - medium: Arbitrary HTTP method dispatch via getattr (<1.1.0) - medium: DoS parsing
  large multipart files (<0.47.2) - low: Unvalidated request path -> hostname poisoning (<1.3.0)

starlette 0.37.2 -> 1.6.0, fastapi 0.111.1 -> 0.141.1

### Refactoring

- Merge ci.yml into release.yml as single workflow
  ([`cffa34e`](https://github.com/xAlexo/FirefoxReaderWebService/commit/cffa34e7ee245b40ce35bb28c3cf0d1414f87eb8))

- Semantic Release runs first, creates tag + release - Docker build+push runs only if release
  happened (released==true) - Docker uses GITHUB_TOKEN for ghcr.io (GH_TOKEN expired) - ci.yml
  deleted, no separate tag-triggered workflow needed


## v0.8.0 (2026-08-16)

### Bug Fixes

- Add trailing newline to Dockerfile
  ([`6b83d5f`](https://github.com/xAlexo/FirefoxReaderWebService/commit/6b83d5fd81d67a708eb572e757ffe7b6208c6929))

- Update Firefox deps for Debian Trixie and tar.xz download
  ([`7b313fd`](https://github.com/xAlexo/FirefoxReaderWebService/commit/7b313fdcc2cd52de464fd226d7701fbba3e516bb))

- apt: libasound2->libasound2t64, libatk-bridge2.0-0->libatk-bridge2.0-0t64 - apt:
  libappindicator3-1->libayatana-appindicator3-1 - apt: add libatk1.0-0t64, libgtk-3-0t64 (modern
  Firefox deps) - apt: drop redundant python3/python3-pip/python3-dev/python3-setuptools - Firefox
  download: tar.bz2->tar.xz (Mozilla switched format)

- Update release workflow for Node 24 compatibility
  ([`d88ad31`](https://github.com/xAlexo/FirefoxReaderWebService/commit/d88ad3132da847bb7dbbb20e509fe10ed2d0629b))

- actions/checkout@v3 -> @v4 (v3 deprecated, breaks auth on Node 24) -
  python-semantic-release@master -> @v9 (stable tag) - use GH_TOKEN consistently (was mixing
  GH_TOKEN and GITHUB_TOKEN)

- Use default GITHUB_TOKEN instead of expired GH_TOKEN secret
  ([`fdd3e79`](https://github.com/xAlexo/FirefoxReaderWebService/commit/fdd3e792c158620dde95a6c73aad7f74f8e35925))

### Chores

- Add pre-commit hooks and ruff linter
  ([`f46eb61`](https://github.com/xAlexo/FirefoxReaderWebService/commit/f46eb611d684f0b3fed1d853168e2102bef95434))

- .pre-commit-config.yaml: trailing-whitespace, end-of-file-fixer, check-merge-conflict, check-yaml,
  check-toml, check-added-large-files, debug-statements, check-docstring-first, ruff (--fix, no
  formatter), codespell - pyproject.toml: [tool.ruff] line-length=120, target py311, select
  E/F/I/W/UP, ignore BLE001 (sentry blind-except pattern)

- Migrate from Poetry to uv
  ([`a2b1aa3`](https://github.com/xAlexo/FirefoxReaderWebService/commit/a2b1aa367abf3b9d23bf41f10d3b3229f497a712))

- pyproject.toml: [tool.poetry] -> PEP 621 [project], hatchling backend - poetry.lock removed,
  uv.lock generated (66 packages) - Dockerfile: uv from ghcr.io/astral-sh/uv, two-stage sync
  --frozen --no-dev - .dockerignore: exclude .git/.github/.idea/.omo - copilot-instructions.md: uv
  sync --no-dev / uv run uvicorn

- Migrate to Python 3.13
  ([`b24ff76`](https://github.com/xAlexo/FirefoxReaderWebService/commit/b24ff7612dfb6aeddb79346dc2a2d1a0b5132346))

- pyproject.toml: requires-python >=3.13,<4.0, ruff target py313 - Dockerfile: FROM python:3.13 -
  uv.lock: regenerated (66 packages, old 3.11/3.12 markers removed)

### Features

- Add /ping health check endpoint
  ([`075eda4`](https://github.com/xAlexo/FirefoxReaderWebService/commit/075eda4d2ccde22633c57b9b0c7eed3e776a34f0))

Opens https://example.com via headless Firefox to verify the full
  Selenium+geckodriver+Firefox+network stack. Returns 200 {status:ok} on success, 500 {status:error}
  on failure.


## v0.7.6 (2025-01-01)

### Bug Fixes

- Открытие по ip
  ([`67e0ca9`](https://github.com/xAlexo/FirefoxReaderWebService/commit/67e0ca9f65fe4d70ad9496cd1f0dd745da798dd1))


## v0.7.5 (2025-01-01)

### Bug Fixes

- Больше логов
  ([`50c3628`](https://github.com/xAlexo/FirefoxReaderWebService/commit/50c3628a7c1180789b26d894b096d581ba6c2b56))


## v0.7.4 (2025-01-01)

### Bug Fixes

- Проверка DNS
  ([`a5402ad`](https://github.com/xAlexo/FirefoxReaderWebService/commit/a5402ad732e5d744ed4d19066f64eb02b56be1e9))


## v0.7.3 (2025-01-01)

### Bug Fixes

- Проверка DNS
  ([`e42cdc5`](https://github.com/xAlexo/FirefoxReaderWebService/commit/e42cdc5223113050071c3de4a5e38fd9791578ef))


## v0.7.2 (2025-01-01)

### Bug Fixes

- Попробовал убрать display
  ([`ef23e9d`](https://github.com/xAlexo/FirefoxReaderWebService/commit/ef23e9d582ec9cdcbd0d4fd9d7f2a15aeeb48837))


## v0.7.1 (2025-01-01)

### Bug Fixes

- Добавлен забытый пакет
  ([`8f8a1a7`](https://github.com/xAlexo/FirefoxReaderWebService/commit/8f8a1a787698ebcfd31e6874c847e195d117acb9))


## v0.7.0 (2025-01-01)

### Features

- Интегрирован sentry
  ([`19d15e1`](https://github.com/xAlexo/FirefoxReaderWebService/commit/19d15e1c0faab766ebd732771a2834cbfbb3abe5))


## v0.6.1 (2024-07-05)

### Bug Fixes

- Use email_from from secrets
  ([`4760887`](https://github.com/xAlexo/FirefoxReaderWebService/commit/4760887d635e403ff17894014cf4431de9c7293f))


## v0.6.0 (2024-07-05)

### Features

- Improve
  ([`5107bb6`](https://github.com/xAlexo/FirefoxReaderWebService/commit/5107bb6204ffe576853a027aa145de65a67244de))


## v0.5.0 (2024-02-23)

### Features

- Add pyroscope
  ([`d5ef397`](https://github.com/xAlexo/FirefoxReaderWebService/commit/d5ef397877e0edfd79f9e8103ab2747b9d398d4c))


## v0.4.5 (2024-02-12)

### Bug Fixes

- One timeout
  ([`7d49018`](https://github.com/xAlexo/FirefoxReaderWebService/commit/7d490187d15cd0084b851254478ded5f29c9d6a8))


## v0.4.4 (2024-02-12)

### Bug Fixes

- If render
  ([`ccf79a3`](https://github.com/xAlexo/FirefoxReaderWebService/commit/ccf79a324132fe42cce4de5b2ae64c3a0dc379ca))


## v0.4.3 (2024-02-12)

### Bug Fixes

- Find reader page content
  ([`be95cf8`](https://github.com/xAlexo/FirefoxReaderWebService/commit/be95cf8b80c21f9f74938950b107810d9f5e672b))


## v0.4.2 (2024-02-12)

### Bug Fixes

- Change wait time
  ([`7070c82`](https://github.com/xAlexo/FirefoxReaderWebService/commit/7070c820a40e9fb3f394643cf8ad702458cb7fc2))


## v0.4.1 (2024-02-12)

### Bug Fixes

- Not installed async-timeout
  ([`bcde65c`](https://github.com/xAlexo/FirefoxReaderWebService/commit/bcde65ca6ec53b39ca61062168399efc35665b8e))


## v0.4.0 (2024-02-12)

### Features

- Add async-timeout
  ([`64beb4a`](https://github.com/xAlexo/FirefoxReaderWebService/commit/64beb4ad33f58de8f1210af34659a2d0b8620f75))


## v0.3.3 (2024-02-12)

### Bug Fixes

- Return 400 if error
  ([`154a576`](https://github.com/xAlexo/FirefoxReaderWebService/commit/154a576e420aef90743723b9ab8bf2ca6f2273ab))


## v0.3.2 (2024-02-11)

### Bug Fixes

- Catch content not found
  ([`38f212d`](https://github.com/xAlexo/FirefoxReaderWebService/commit/38f212d7ecb2a552e0f88e021918528dd0c9a6f1))


## v0.3.1 (2024-02-08)

### Bug Fixes

- Get content from firefox
  ([`02297ad`](https://github.com/xAlexo/FirefoxReaderWebService/commit/02297ad2bcdfff1802cdd89b99a32a8fa454de5a))


## v0.3.0 (2024-01-05)

### Features

- Getting html without reading mode
  ([`fef5f7c`](https://github.com/xAlexo/FirefoxReaderWebService/commit/fef5f7c6c149643e9bad8d403d7cb588498f5157))


## v0.2.3 (2024-01-04)

### Bug Fixes

- Getting content
  ([`fa251d4`](https://github.com/xAlexo/FirefoxReaderWebService/commit/fa251d4f407ea2e493c9888b4b30341f756c35ef))


## v0.2.2 (2024-01-04)

### Bug Fixes

- Dockerfile
  ([`7505161`](https://github.com/xAlexo/FirefoxReaderWebService/commit/75051613f36bd2ec2458d0dd28e98c20a583378d))


## v0.2.1 (2024-01-04)

### Bug Fixes

- Add requirement
  ([`1cf5662`](https://github.com/xAlexo/FirefoxReaderWebService/commit/1cf5662981e914a7278b94a30e62a23e94b66f02))


## v0.2.0 (2024-01-04)

### Bug Fixes

- Update getting data from page
  ([`8109c9f`](https://github.com/xAlexo/FirefoxReaderWebService/commit/8109c9f373b4608d6f4569951a80409c93fa04f6))

### Features

- Update docker
  ([`edb722a`](https://github.com/xAlexo/FirefoxReaderWebService/commit/edb722ab800b7da564702c65ca88c22466d07c61))


## v0.1.0 (2024-01-04)

### Features

- Update geckodriver
  ([`a522f7e`](https://github.com/xAlexo/FirefoxReaderWebService/commit/a522f7e84b9eb94d1bd6ddfee52984db3b3bcf9e))


## v0.0.0 (2023-09-16)
