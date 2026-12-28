# Build stage
FROM python:3.13.18-slim-trixie AS builder

COPY --from=ghcr.io/astral-sh/uv:0.14.0 /uv /uvx /bin/

ENV UV_LINK_MODE=copy
ENV UV_COMPILE_BYTECODE=1
ENV UV_PYTHON_DOWNLOADS=never

WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen --no-dev --no-install-project

COPY reader_web_service ./reader_web_service
COPY README.md ./
RUN uv sync --frozen --no-dev

# Runtime stage: camoucat browser + Tor
FROM python:3.13.18-slim-trixie AS runner

ENV LANG=C.UTF-8
ENV LC_ALL=C.UTF-8
ENV PYTHONUNBUFFERED=1
ENV PATH="/app/.venv/bin:$PATH"

RUN apt-get update && apt-get install -y --no-install-recommends \
    fonts-liberation libayatana-appindicator3-1 libasound2t64 \
    libatk-bridge2.0-0t64 libatk1.0-0t64 libgtk-3-0t64 \
    libnspr4 libnss3 lsb-release xdg-utils libxss1 libdbus-glib-1-2 \
    libx11-xcb1 curl unzip wget xvfb xz-utils \
    tor obfs4proxy tini netcat-openbsd \
    && apt-get clean \
    && rm -rf /var/lib/apt/lists/*

RUN mkdir -p /etc/tor /var/lib/tor /var/log/tor \
    && chown -R root:root /var/lib/tor /var/log/tor

WORKDIR /app
COPY --from=builder /app /app

# Fetch the browser build paired with the pinned camoucat package
# (camoucat_pin/browser-pin.json) and fail the build if its launcher cannot
# find the executable. The launch pins os='linux', so the macOS-only (M),
# macOS/Windows (MW) and Windows-only (W) font groups are never read; dropping
# them saves ~1.5GB. See fonts/groups.json → readBy.lin.
RUN python -m camoucat fetch \
    && rm -rf /root/.cache/camoucat/browsers/*/*/fonts/M \
              /root/.cache/camoucat/browsers/*/*/fonts/MW \
              /root/.cache/camoucat/browsers/*/*/fonts/W \
    && python -c "from camoucat.pkgman import launch_path; launch_path()"

COPY torrc /etc/tor/torrc
COPY entrypoint.sh /usr/local/bin/entrypoint.sh

RUN chmod 0644 /etc/tor/torrc \
    && chmod 0755 /usr/local/bin/entrypoint.sh

ENTRYPOINT ["/usr/bin/tini", "--", "/usr/local/bin/entrypoint.sh"]
CMD ["uvicorn", "reader_web_service:app", "--host", "0.0.0.0", "--port", "8095"]
