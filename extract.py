"""Запускает проект Compose через WSL или SSH и открывает туннель noVNC."""

import argparse
import os
import shlex
import subprocess
import sys
from pathlib import Path


COMPOSE_ACTIONS = {
    "build": ("build", "browser", "worker"),
    "up": ("up", "-d", "--wait", "browser"),
    "ps": ("ps", "-a"),
    "logs": ("logs", "--tail", "60", "browser"),
    "stop": ("stop", "browser"),
}


def novnc_port(value: str) -> int:
    """Проверяет номер порта для обоих концов SSH-туннеля."""
    port = int(value)
    if not 1 <= port <= 65535:
        raise argparse.ArgumentTypeError("Укажите порт от 1 до 65535")
    return port


def main() -> int:
    """Выполняет выбранную команду и возвращает её код завершения."""
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--target", choices=("local", "remote"), default="local")
    parser.add_argument("--ssh-host", default=os.environ.get("EXTRACT_SSH_HOST"),
                        help="SSH-пользователь и хост либо псевдоним из SSH-конфигурации")
    parser.add_argument("--remote-dir", default=os.environ.get("EXTRACT_REMOTE_DIR"),
                        help="абсолютный путь к проекту на SSH-сервере")
    parser.add_argument("--wsl-distro", help="дистрибутив WSL в Windows")
    actions = parser.add_subparsers(dest="action", required=True)
    actions.add_parser("build", help="собрать образы браузера и worker")
    actions.add_parser("up", help="запустить браузер и дождаться готовности")
    actions.add_parser("ps", help="показать состояние контейнеров")
    actions.add_parser("logs", help="показать последние сообщения браузера")
    actions.add_parser("stop", help="остановить браузер")
    worker = actions.add_parser("worker", help="выполнить один сценарий в открытом браузере")
    worker.add_argument("worker_args", nargs=argparse.REMAINDER,
                        help="аргументы worker после разделителя --")
    tunnel = actions.add_parser("tunnel", help="открыть SSH-туннель для noVNC")
    tunnel.add_argument("--novnc-port", type=novnc_port, default=6081,
                        help="порт на сервере и на клиенте (по умолчанию 6081)")
    args = parser.parse_args()

    if args.target == "remote" and not args.ssh_host:
        parser.error("Укажите --ssh-host или EXTRACT_SSH_HOST")
    if args.action == "tunnel":
        if args.target != "remote":
            parser.error("Для команды tunnel укажите --target remote")
        address = f"127.0.0.1:{args.novnc_port}"
        print(f"Адрес noVNC после подключения SSH: http://{address}/", flush=True)
        command = [
            "ssh", "-N", "-o", "ExitOnForwardFailure=yes",
            "-L", f"{address}:{address}", "--", args.ssh_host,
        ]
    else:
        command = ["docker", "compose", "-f", "docker-compose.yaml"]
        if args.action == "worker":
            worker_args = args.worker_args
            if worker_args[:1] == ["--"]:
                worker_args = worker_args[1:]
            command += ["run", "--rm", "-T", "--name", "extract-worker", "worker", *worker_args]
        else:
            command.extend(COMPOSE_ACTIONS[args.action])

        if args.target == "remote":
            if not args.remote_dir or not args.remote_dir.startswith("/"):
                parser.error("Укажите абсолютный путь в --remote-dir или EXTRACT_REMOTE_DIR")
            remote_command = f"cd {shlex.quote(args.remote_dir)} && exec {shlex.join(command)}"
            command = ["ssh", "-T", "--", args.ssh_host, remote_command]

    cwd = Path(__file__).resolve().parent
    if args.target == "local" and sys.platform == "win32":
        wsl = ["wsl.exe"]
        if args.wsl_distro:
            wsl.extend(["--distribution", args.wsl_distro])
        command = [*wsl, "--cd", str(cwd), "--exec", *command]

    try:
        return subprocess.run(command, cwd=cwd, check=False).returncode
    except OSError as error:
        print(f"Не удалось запустить {command[0]}: {error}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        return 130


if __name__ == "__main__":
    sys.exit(main())
