FROM debian:13-slim@sha256:8aa5a7bf5a1955bddbe7d74fcdd0b91ab30e74362a8b73af672b0481b35b44a0 AS base

RUN apt-get update \
    && apt-get install -y --no-install-recommends ca-certificates \
    && rm -rf /var/lib/apt/lists/* \
    && useradd --create-home --uid 1000 browser

COPY --from=ghcr.io/astral-sh/uv:0.13.5 /uv /usr/local/bin/uv
ENV UV_PYTHON_INSTALL_DIR=/opt/python UV_PYTHON_BIN_DIR=/opt/bin \
    UV_HTTP_TIMEOUT=180 UV_SYSTEM_CERTS=true \
    PATH="/app/.venv/bin:${PATH}" PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
WORKDIR /app

FROM base AS worker
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --only-group worker --no-install-project --no-cache
COPY worker/ ./worker/
USER browser
ENTRYPOINT ["python", "/app/worker/main.py"]

FROM base AS desktop
RUN apt-get update \
    && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
        dbus-x11 ffmpeg fonts-liberation fonts-noto-core fonts-noto-cjk fonts-noto-color-emoji \
        libasound2t64 libdbus-glib-1-2 libegl1 libegl-mesa0 libgl1-mesa-dri \
        libgtk-3-0t64 libnspr4 libnss3 libx11-xcb1 mesa-utils net-tools \
        novnc openbox websockify wmctrl x11vnc xvfb \
    && rm -rf /var/lib/apt/lists/* \
    && install -d -m 1777 /tmp/.X11-unix \
    && install -d -m 0700 -o browser -g browser /home/browser/profile \
    && install -d -m 0755 -o browser -g browser /run/playwright \
    && ln -s vnc.html /usr/share/novnc/index.html \
    && echo '{"autoconnect":true,"resize":"scale"}' > /usr/share/novnc/defaults.json

ENV DISPLAY=:99 HOME=/home/browser LIBGL_ALWAYS_SOFTWARE=true GALLIUM_DRIVER=llvmpipe

FROM desktop AS runtime
RUN --mount=type=bind,source=browser/assets,target=/assets \
    python3 /assets/install.py && test -x /opt/camoucat/camoucat \
    && test -s /opt/singlefile/manifest.json
ENV CAMOUCAT_EXECUTABLE_PATH=/opt/camoucat/camoucat

FROM runtime AS camoucat
COPY pyproject.toml uv.lock .python-version ./
RUN uv sync --locked --no-dev --no-install-project --no-cache
RUN --mount=type=bind,source=browser/model,target=/model python /model/install.py
COPY --chmod=755 browser/start.sh /usr/local/bin/start-browser
COPY --chmod=755 browser/profile.sh /usr/local/bin/profile
COPY browser/browser.py browser/healthcheck.py ./
RUN install -d -m 0700 -o browser -g browser /home/browser/snapshots
USER browser
ENTRYPOINT ["/usr/local/bin/start-browser"]
CMD ["profile", "run"]
