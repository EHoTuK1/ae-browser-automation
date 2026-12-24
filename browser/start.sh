#!/bin/bash
set -euo pipefail

# Закрываем Camoucat и ждём записи профиля до остановки дисплея.
pids=()
browser_pid=
shutdown() {
    trap - EXIT
    trap '' INT TERM
    if [[ -n "$browser_pid" ]]; then
        kill -TERM "$browser_pid" 2>/dev/null || true
        wait "$browser_pid" 2>/dev/null || true
    fi
    for pid in "${pids[@]}"; do
        kill -TERM "$pid" 2>/dev/null || true
        wait "$pid" 2>/dev/null || true
    done
}
trap shutdown EXIT
trap 'exit 0' INT TERM

start() {
    "$@" &
    pids=("$!" "${pids[@]}")
}

wait_for() {
    local service=$1
    local pid=$2
    shift 2
    for ((attempt=0; attempt<450; attempt++)); do
        if "$@" >/dev/null 2>&1; then
            return
        fi
        kill -0 "$pid" 2>/dev/null || break
        sleep 0.1
    done
    echo "Не удалось запустить $service" >&2
    exit 1
}

start Xvfb "$DISPLAY" -screen 0 1366x768x24 -nolisten tcp -noreset -displayfd 3 3>/tmp/display
wait_for Xvfb "$!" test -s /tmp/display

start openbox --sm-disable
wait_for Openbox "$!" wmctrl -m

browser_window() {
    wmctrl -lx | grep -Ei 'Navigator\.|camoucat|firefox'
}
"$@" &
browser_pid=$!
wait_for Camoucat "$browser_pid" browser_window
wmctrl -r :ACTIVE: -b add,maximized_vert,maximized_horz

start x11vnc -display "$DISPLAY" -localhost -noipv6 -rfbport 5900 \
    -forever -shared -nopw -noxdamage -repeat -quiet
vnc_ready() {
    netstat -lnt | grep -F '127.0.0.1:5900 '
}
wait_for x11vnc "$!" vnc_ready

start websockify --web /usr/share/novnc \
    --auth-plugin ExpectOrigin --auth-source "${NOVNC_ORIGIN:-http://127.0.0.1:6081}" \
    6080 127.0.0.1:5900
wait -n "$browser_pid" "${pids[@]}"
