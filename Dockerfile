# syntax=docker/dockerfile:1

FROM python:3.12-slim-trixie AS dependencies

COPY --from=ghcr.io/astral-sh/uv:0.13.1 /uv /usr/local/bin/uv
ENV UV_PYTHON_DOWNLOADS=never UV_NO_CACHE=1
WORKDIR /app
COPY pyproject.toml uv.lock README.md ./
RUN uv sync --locked --no-dev

FROM python:3.12-slim-trixie AS singlefile

ADD --checksum=sha256:93106813fcd9afcf6905ac06dc221654c8b16b7832aee151c64d903c67e05497 \
    https://github.com/gildas-lormeau/SingleFile-MV3/releases/download/v1.44.0/singlefile-extension-chromium.zip \
    /tmp/singlefile.zip
RUN python -m zipfile -e /tmp/singlefile.zip /opt/singlefile \
    && test -f /opt/singlefile/manifest.json

FROM python:3.12-slim-trixie

RUN apt-get update \
    && apt-get install -y --no-install-recommends \
        ca-certificates chromium chromium-sandbox fonts-liberation tzdata xauth xvfb \
    && rm -rf /var/lib/apt/lists/*

RUN apt-get update \
    && apt-get install -y --no-install-recommends xdotool \
    && rm -rf /var/lib/apt/lists/*

RUN useradd --create-home --uid 1000 browser \
    && install -d -m 0700 -o browser -g browser /app/storage /app/storage/profile /app/storage/snapshots

WORKDIR /app
COPY --from=dependencies /app/.venv .venv
COPY main.py ./
COPY scripts/ scripts/
COPY --from=singlefile /opt/singlefile/ /opt/singlefile/

ENV AE_BROWSER_BIN_PATH=/usr/bin/chromium \
    AE_CHROMIUM_ANGLE=swiftshader \
    AE_PROFILE_DIR=/app/storage/profile \
    AE_SINGLEFILE_DIR=/opt/singlefile \
    AE_SNAPSHOTS_DIR=/app/storage/snapshots \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1

USER browser
CMD ["sh", "-ec", "mkdir -p \"$AE_PROFILE_DIR\" \"$AE_SNAPSHOTS_DIR\"; exec flock --nonblock \"$AE_PROFILE_DIR/.run.lock\" xvfb-run --auto-servernum --server-args=\"-screen 0 1920x1080x24\" /app/.venv/bin/python \"${AE_BROWSER_SCRIPT:-scripts/first_test.py}\""]
