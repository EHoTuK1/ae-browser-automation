# AE Browser Automation

## Разработка в VS Code

Запусти Docker Desktop в режиме Linux-контейнеров. Открой папку `ae-browser-automation` в VS Code с расширением [Dev Containers](https://marketplace.visualstudio.com/items?itemName=ms-vscode-remote.remote-containers). Нажми `Ctrl+Shift+P` и выбери **Dev Containers: Reopen in Container**.

VS Code запустит контейнер из локального образа `ae-browser-automation-browser-check:latest` и откроет исходники в `/workspace`. Правки сохраняются в рабочей папке Windows. Python для редактирования и отладки берётся из `/app/.venv/bin/python`. Терминал VS Code открывается внутри Linux-контейнера, а при закрытии окна VS Code останавливает контейнер. В следующий раз проект можно открыть через **File → Open Recent**.

Проверка браузера запускается по необходимости из терминала VS Code:

```bash
flock --nonblock "$AE_PROFILE_DIR/.run.lock" xvfb-run --auto-servernum --server-args="-screen 0 1920x1080x24" /app/.venv/bin/python scripts/first_test.py
```

Для первого создания образа или обновления зависимостей после изменения `uv.lock` выполни `docker compose build browser-check` в корне проекта на Windows. Если контейнер уже создан, примени новый образ через **Dev Containers: Rebuild Container**. Правки Python-файлов видны сразу.

## Запуск в Docker

Используй Docker Compose в режиме Linux-контейнеров. Образ содержит Linux Chromium, Python 3.12 и зависимости из `uv.lock`. При сборке Docker скачивает [SingleFile 1.44.0 для Chromium](https://github.com/gildas-lormeau/SingleFile-MV3/releases/tag/v1.44.0) и проверяет SHA-256 архива.

Из корня проекта выполни:

```powershell
docker compose run --build --rm browser-check
```

Контейнер запускает `scripts/first_test.py`, последовательно проверяет BrowserScan, CreepJS, SannySoft и Pixelscan в одной вкладке и сохраняет HTML каждого запуска в отдельную папку в `/app/storage/snapshots`. Том `storage` смонтирован в `/app/storage` и сохраняется после `run --rm`. Если результат проверки отрицательный, скрипт всё равно сохраняет загруженную страницу и возвращает код `1` по завершении.

В Linux-контейнере `xdotool` отправляет штатную комбинацию SingleFile `Ctrl+Shift+Y` в окно Chromium внутри Xvfb. Если в сохранённом профиле назначено другое сочетание, проверь настройку SingleFile на странице `chrome://extensions/shortcuts`.

Профиль «Основной пользователь» сохраняется в `/app/storage/profile` в том же томе. При запуске Python напрямую на Windows профиль хранится в `.chromium-profile`.

Compose использует [профиль seccomp из Playwright v1.64.1](https://github.com/microsoft/playwright/blob/v1.64.1/utils/docker/seccomp_profile.json), чтобы Chromium мог запускать свою песочницу в Linux-контейнере.

WebGL и WebGL2 в контейнере работают через программный рендерер SwiftShader. SannySoft показывает его в строке `WebGL Renderer` и может оценить эту строку как `failed`. Скрипт выводит результат проверки и сохраняет HTML независимо от этой оценки.

## Развёртывание на Debian

Для запуска на хосте нужны Docker Engine, Buildx и Compose. Git нужен для клонирования. Python, uv, Chromium, Xvfb и SingleFile входят в сборку контейнера.

### Установка Docker

Если Docker Engine, Buildx и Compose уже установлены, переходи к сборке. На чистом Debian установи Docker из [официального APT-репозитория](https://docs.docker.com/engine/install/debian/#install-using-the-apt-repository).

```bash
sudo apt-get update
sudo apt-get install -y ca-certificates curl git
sudo install -d -m 0755 /etc/apt/keyrings
sudo curl -fsSL https://download.docker.com/linux/debian/gpg -o /etc/apt/keyrings/docker.asc
sudo chmod a+r /etc/apt/keyrings/docker.asc

. /etc/os-release
sudo tee /etc/apt/sources.list.d/docker.sources >/dev/null <<EOF
Types: deb
URIs: https://download.docker.com/linux/debian
Suites: ${VERSION_CODENAME}
Components: stable
Architectures: $(dpkg --print-architecture)
Signed-By: /etc/apt/keyrings/docker.asc
EOF

sudo apt-get update
sudo apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
sudo systemctl enable --now docker
sudo docker compose version
```

### Сборка и проверки

Укажи URL своего репозитория в команде `git clone`. Сборка скачивает базовые образы, системные и Python-зависимости и SingleFile.

```bash
git clone 'URL_репозитория' ae-browser-automation
cd ae-browser-automation
```

Для хранения данных в `/home/user/storage` один раз создай подкаталоги под пользователем `user` и подключи `compose.debian.yaml` как локальный override. При уже существующем `compose.override.yaml` добавь в него настройки тома из `compose.debian.yaml`.

```bash
install -d -m 0700 /home/user/storage/profile /home/user/storage/snapshots
ln -s compose.debian.yaml compose.override.yaml
sudo docker compose build browser-check
```

В результате профиль доступен на хосте в `/home/user/storage/profile`, а HTML — в `/home/user/storage/snapshots`. Контейнер пишет от UID и GID `1000`. Для другого пути задай `AE_HOST_STORAGE_DIR` в локальном `.env`, указав существующий абсолютный каталог, доступный этому пользователю.

#### Перенос данных из двух старых томов

Если на сервере есть прежние тома, дождись окончания активных прогонов и выполни команды перед первым запуском с новым хранилищем. Исходные тома подключаются только для чтения. Копирование сохраняет существующие файлы в папках назначения.

```bash
sudo docker volume inspect ae-browser-automation_chromium-profile ae-browser-automation_snapshots >/dev/null &&
sudo docker run --rm --network none \
  --mount type=volume,source=ae-browser-automation_chromium-profile,target=/old-profile,readonly \
  --mount type=volume,source=ae-browser-automation_snapshots,target=/old-snapshots,readonly \
  --mount type=bind,source=/home/user/storage,target=/storage \
  ae-browser-automation-browser-check:latest sh -ec '
    cp -a --update=none /old-profile/. /storage/profile/
    cp -a --update=none /old-snapshots/. /storage/snapshots/
  '
```

#### Запуск

Быстрая проверка открывает локальную страницу и печатает `Pydoll Chromium OK`.

```bash
sudo docker compose run --rm -T browser-check /app/.venv/bin/python main.py
```

Полный прогон обращается к внешним сайтам и сохраняет HTML в Docker-том.

```bash
sudo docker compose run --rm -T browser-check
```

Полный прогон ждёт завершения загрузки каждой страницы до 90 секунд. Действующий лимит появляется в начале прогона в строке `[CONFIG] Page load timeout`. После обновления исходников используй `--build`, чтобы пересобрать образ. Лимит можно задать при запуске через `AE_NAVIGATION_TIMEOUT`.

```bash
sudo docker compose run --build --rm -T -e AE_NAVIGATION_TIMEOUT=120 browser-check
```

Обе проверки ждут ответа Chromium через DevTools до 30 секунд. Если запуск на сервере занимает больше времени, увеличь тайм-аут в секундах через `AE_BROWSER_START_TIMEOUT`.

```bash
sudo docker compose run --rm -T -e AE_BROWSER_START_TIMEOUT=60 \
  browser-check /app/.venv/bin/python main.py
```

### Просмотр и выгрузка снапшотов

С привязкой к `/home/user/storage` файлы доступны напрямую на Debian.

```bash
ls -lt /home/user/storage/snapshots
```

Просмотреть и выгрузить файлы также можно через Compose.

```bash
sudo docker compose run --rm -T browser-check ls -lt /app/storage/snapshots
sudo docker compose run --rm -T browser-check tar -czf - -C /app/storage/snapshots . \
  > "../snapshots-$(date +%Y%m%d-%H%M%S).tar.gz"
```

Вторая команда выгружает архив в каталог рядом с репозиторием. `docker compose down` сохраняет том `storage`. С флагом `--volumes` Compose удаляет том Docker. Если том привязан к каталогу хоста, файлы остаются в этом каталоге.

## Запуск на Windows

```powershell
uv run --no-sync python -X utf8 scripts/first_test.py
```

## Снапшот каталога НАШ.ДОМ.РФ

Скрипт открывает каталог строящихся новостроек Новосибирска с текущими настройками Chromium. Через 11 секунд после загрузки он запускает SingleFile, дожидается `nashdom-novosibirsk.html` и закрывает браузер.

На Windows из корня проекта выполни:

```powershell
uv run --no-sync python -X utf8 scripts/capture_nashdom.py
```

Через Docker Compose:

```sh
docker compose run --build --rm -T -e AE_BROWSER_SCRIPT=scripts/capture_nashdom.py browser-check
```

Путь к файлу появится в строке `[SAVED]`. По умолчанию на Windows файл пишется в `snapshots`, в Docker в `/app/storage/snapshots` на томе `storage`.
