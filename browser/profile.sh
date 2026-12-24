#!/bin/bash
# Один владелец рабочего профиля, включая операции переноса между хостами.
set -euo pipefail
umask 077
cd /home/browser/profile
exec 9<.
if ! flock --nonblock 9; then
    echo "Профиль занят. Сначала остановите Camoucat." >&2
    exit 1
fi

archive=/backup/profile.tar.gz
case "${1:-}" in
    run)
        mkdir -p default
        cd /app
        exec python /app/browser.py
        ;;
    export)
        if [[ ! -s default/prefs.js || -e "$archive" ]]; then
            echo "Нет инициализированного профиля или архив уже существует." >&2
            exit 1
        fi
        temp=$(mktemp /backup/.profile.XXXXXXXX)
        trap 'rm -f -- "$temp"' EXIT
        tar -czf "$temp" -C default .
        mv -nT "$temp" "$archive"
        test ! -f "$temp"
        echo "Профиль сохранён в $archive"
        ;;
    import)
        if [[ -e default || ! -s "$archive" ]]; then
            echo "Нужны новый том без профиля и непустой архив $archive." >&2
            exit 1
        fi
        temp=$(mktemp -d .restore.XXXXXXXX)
        trap 'rm -rf -- "$temp"' EXIT
        tar -xzf "$archive" --no-same-owner --no-same-permissions -C "$temp"
        test -s "$temp/prefs.js" || { echo "В архиве отсутствует prefs.js" >&2; exit 1; }
        mv -T "$temp" default
        echo "Профиль восстановлен"
        ;;
    *)
        echo "Укажите run, export или import." >&2
        exit 2
        ;;
esac
