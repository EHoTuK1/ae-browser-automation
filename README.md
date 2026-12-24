# Camoucat и Playwright в Docker

`browser` держит один графический сеанс Camoucat с постоянным профилем. Окно доступно через noVNC. `worker` подключается через сеть Compose, выполняет сценарий в существующей вкладке, печатает результаты и завершает своё подключение. Браузер остаётся запущенным и доступным через noVNC между вызовами worker.

## Запуск

Нужны Docker с Linux-контейнерами `linux/amd64`, Compose с поддержкой `--wait` и интернет для первой сборки. В PowerShell перейдите в каталог проекта.

```powershell
Set-Location 'C:\Users\Admin\Documents\Study\Projects\experiment'
docker compose build browser worker
docker compose up -d --wait browser
Start-Process 'http://127.0.0.1:6081/'
```

Проект Compose называется `extract`. Локальные образы называются `browser:local` и `worker:local`. Сервис `browser` использует именованный том `experiment-camoucat-profile`. Скрипт профиля блокирует одновременный запуск двух владельцев тома.

В Linux откройте [http://127.0.0.1:6081/](http://127.0.0.1:6081/) в локальном браузере. В noVNC доступны адресная строка, вкладки и DevTools. Закрытие страницы noVNC оставляет сеанс активным. Закрытие последнего окна Camoucat завершает браузерный сервис.

## Запуск из Windows через WSL или SSH

`extract.py` принимает `--target local` и `--target remote`. По умолчанию используется `local`. Скрипту нужен только Python, контейнеры по-прежнему запускаются тем же Compose-файлом. Команды ниже выполняются в PowerShell из каталога проекта. Для SSH нужен клиент OpenSSH в Windows.

### Локальный WSL

Docker Compose должен быть доступен в дистрибутиве WSL. Чтобы выбрать дистрибутив, передайте `--wsl-distro Ubuntu` перед командой. При запуске скрипта из терминала WSL Compose выполняется в том же дистрибутиве.

```powershell
uv run --no-project --python 3.11 python extract.py build
uv run --no-project --python 3.11 python extract.py up
uv run --no-project --python 3.11 python extract.py worker 'Firefox Playwright locators'
```

Откройте [http://127.0.0.1:6081/](http://127.0.0.1:6081/). Если задаёте `NOVNC_PORT` для локального запуска через WSL, поместите его в `.env` рядом с Compose-файлом.

### Linux-сервер и noVNC

Подготовьте Linux-сервер `amd64` с Docker Engine, Buildx и Compose. У SSH-пользователя должен работать `docker compose version` и быть доступ к Docker. Сервер SSH должен разрешать локальную переадресацию портов.

1. Разместите рабочую копию проекта на сервере, например в `/home/user/experiment`. Клонируйте репозиторий или перенесите исходники через SFTP. При обновлении заменяйте код в этой серверной копии. Worker читает файлы из её каталога `worker/`.
2. В PowerShell укажите адрес и путь к этой копии. Вместо `user@server` можно задать псевдоним из SSH-конфигурации, в том числе с нестандартным SSH-портом.

   ```powershell
   $env:EXTRACT_SSH_HOST = 'user@server'
   $env:EXTRACT_REMOTE_DIR = '/home/user/experiment'
   uv run --no-project --python 3.11 python extract.py --target remote build
   uv run --no-project --python 3.11 python extract.py --target remote up
   ```

3. В отдельном окне PowerShell запустите туннель. Для туннеля достаточно адреса SSH.

   ```powershell
   uv run --no-project --python 3.11 python extract.py --target remote --ssh-host user@server tunnel
   ```

   Пока команда выполняется, откройте [http://127.0.0.1:6081/](http://127.0.0.1:6081/). Закройте туннель через **Ctrl+C**.

4. В первом окне запустите worker. Сценарий поиска будет виден в noVNC. Чтобы прочитать текущие результаты без навигации, передайте `--current` после разделителя `--`.

   ```powershell
   uv run --no-project --python 3.11 python extract.py --target remote worker 'Firefox Playwright locators'
   uv run --no-project --python 3.11 python extract.py --target remote worker -- --current
   ```

Команды `ps`, `logs` и `stop` работают с выбранной целью. Если на Windows уже занят порт 6081, задайте, например, `NOVNC_PORT=6082` в серверном `.env` до команды `up`. Откройте туннель с `tunnel --novnc-port 6082` и перейдите на [http://127.0.0.1:6082/](http://127.0.0.1:6082/). Номер порта с обеих сторон одинаковый из-за проверки Origin.

При запуске задания непосредственно на сервере используйте Compose из того же каталога проекта, например `docker compose run --rm -T --name extract-worker worker --current`. Имя контейнера удерживает один одновременный запуск worker на сервере.

## Поиск и повторное подключение

```powershell
# Поиск Python Playwright documentation
docker compose run --rm --name extract-worker worker

# Поиск с другим запросом
docker compose run --rm --name extract-worker worker 'Firefox Playwright locators'

# Чтение текущей выдачи без навигации и отправки запроса
docker compose run --rm --name extract-worker worker --current
```

Worker использует единственную вкладку или определяет активную по фокусу и видимости. Если Camoucat сообщает одинаковое состояние для нескольких окон, укажите номер вкладки в порядке Playwright, например `docker compose run --rm worker --current --tab 2`. Нумерация начинается с 1.

Каждая строка stdout содержит заголовок и URL, разделённые табуляцией. Когда Google отдаёт промежуточную ссылку, в выдаче может быть адрес вида `google.com/goto`. При запросе согласия, CAPTCHA или таймауте worker печатает причину в stderr и завершается с ненулевым кодом. Состояние вкладки можно проверить через noVNC. Если Google запросил согласие, выберите вариант вручную и повторите команду поиска.

Для изменения сценария отредактируйте `worker/main.py` на хосте и снова выполните нужную команду `docker compose run`. Compose монтирует `worker/` в режиме только чтения. После изменения зависимостей достаточно `docker compose build worker`.

## Снимки страниц

При сборке образа `browser` устанавливается [SingleFile 1.48.1](https://addons.mozilla.org/en-US/firefox/addon/single-file/) из Mozilla Add-ons. Для уже запущенного проекта соберите образ и пересоздайте контейнер браузера.

```powershell
docker compose up -d --wait --build browser
```

В окне noVNC откройте нужную страницу и нажмите кнопку **SingleFile** на панели расширений. В Linux-сеансе также доступно сочетание **Ctrl+Alt+S**. Для автосохранения после загрузки страницы включите **Auto-save** в контекстном меню SingleFile для нужной вкладки.

SingleFile сохраняет страницу одним HTML-файлом в `/home/browser/snapshots`. Это каталог загрузок Camoucat и точка монтирования именованного Docker-тома `snapshots`. Файлы сохраняются при пересоздании контейнера. Переменная `SNAPSHOTS_VOLUME` позволяет выбрать отдельный том для проверки.

```powershell
docker compose exec browser ls -lh /home/browser/snapshots
New-Item -ItemType Directory -Force snapshots
docker compose cp browser:/home/browser/snapshots/. ./snapshots
```

## Управление

```powershell
# Состояние сервисов и последние логи браузера
docker compose ps -a
docker compose logs --tail 60 browser

# Остановить работающий worker из второго терминала
docker stop extract-worker

# Корректно остановить Camoucat и сохранить профиль
docker compose stop browser

# Поднять Camoucat с тем же профилем
docker compose up -d --wait browser
```

Пока работает `browser`, повторные вызовы worker сохраняют URL, DOM, состояние JavaScript, cookies, localStorage и sessionStorage. Обновление кода worker само по себе не перезагружает страницу. Режим поиска выполняет навигацию по запросу, `--current` читает страницу на месте.

После остановки самого браузера данные, записанные в профиль, остаются в томе. Это включает cookies с действующим сроком хранения и localStorage. Состояние JavaScript в памяти существует до завершения браузерного процесса. Для обычной остановки используйте `docker compose stop browser`. Ключ `docker compose down -v` удаляет тома, включая профиль и снимки страниц.

## Доступ и SSH

Compose публикует только порт noVNC на `127.0.0.1`. Playwright слушает порт `8765` внутри сети Compose, а VNC слушает loopback контейнера. Используйте адрес `127.0.0.1` в браузере, поскольку websockify проверяет Origin. Переменная `NOVNC_PORT` позволяет сменить порт и соответствующий Origin.

Из Windows подключитесь к Linux-серверу по SSH, заменив `user@server` своим адресом. Локальный порт 6081 должен быть свободен.

```powershell
ssh -N -o ExitOnForwardFailure=yes -L 127.0.0.1:6081:127.0.0.1:6081 user@server
```

Пока SSH-туннель открыт, используйте [http://127.0.0.1:6081/](http://127.0.0.1:6081/). У VNC и Playwright нет аутентификации. Доступ рассчитан на доверенные локальные процессы и контейнеры проекта.

Часовой пояс Camoucat задан переменной TZ сервиса browser в Docker Compose. По умолчанию используется Asia/Krasnoyarsk (UTC+7).

## Постоянный профиль

Рабочий каталог профиля внутри тома — `/home/browser/profile/default`. Имя тома переопределяется через `CAMOUCAT_PROFILE_VOLUME`. Для изолированной проверки можно задать отдельный том и имя проекта Compose.

```powershell
$env:CAMOUCAT_PROFILE_VOLUME = 'experiment-camoucat-test-profile'
$env:SNAPSHOTS_VOLUME = 'experiment-test-snapshots'
$env:NOVNC_PORT = '6082'
docker compose -p experiment-test up -d --wait browser
docker compose -p experiment-test stop browser
Remove-Item Env:CAMOUCAT_PROFILE_VOLUME, Env:SNAPSHOTS_VOLUME, Env:NOVNC_PORT
```

Для переноса существующего профиля заранее создайте каталог `volume/backups` на хосте. На Linux UID 1000 должен иметь право записи в него. Экспорт отклоняется, если профиль занят или файл `profile.tar.gz` уже существует.

```powershell
New-Item -ItemType Directory -Force volume/backups
docker compose stop browser
docker compose run --rm --no-deps -T -v ./volume/backups:/backup --entrypoint profile browser export
Get-FileHash volume/backups/profile.tar.gz
```

Перенесите архив по защищённому каналу и проверьте SHA-256. Архив содержит приватные данные и должен храниться отдельно от Git, образов и снимков страниц. Импортируйте в новый том до первого запуска браузера с этим томом.

```powershell
$env:CAMOUCAT_PROFILE_VOLUME = 'experiment-camoucat-restored'
docker compose build browser
docker compose run --rm --no-deps -T -v ./volume/backups:/backup --entrypoint profile browser import
docker compose up -d --wait browser
```

## Как устроено подключение

Camoucat 0.5.12 и Camoucore 0.8.3 запускаются через `AsyncCamoucat` с `headless=False`, `passthrough=True`, `persistent_context=True`, `no_viewport=True` и отключённой телеметрией. Playwright 1.62.0 возвращает `Browser` через `context.browser`. Нативный `browser.bind()` публикует уже запущенный браузер в режиме совместного доступа, в котором `firefox.connect()` получает постоянный контекст и его вкладки. Worker завершает свой процесс Playwright после каждой команды. Жизненным циклом контекста владеет браузерный контейнер.

`bind()` выдаёт новый путь WebSocket при каждом запуске. Browser атомарно записывает URL в отдельный служебный том, доступный worker только для чтения. Том профиля доступен только browser. Healthcheck открывает noVNC по HTTP, подключается к Playwright как новый клиент и проверяет наличие вкладки. Compose ждёт этого статуса перед запуском worker.

Два образа собираются из одного Dockerfile. Worker содержит Python и зависимости клиента Playwright из группы `worker` в `uv.lock`. Browser использует проверенный архив Camoucat 159.0-beta.48, Xvfb 1366×768, Openbox, x11vnc, websockify и программный рендеринг Mesa llvmpipe. Если в `browser/assets/` и `browser/model/` есть локальные архивы, сборка использует их с прежней проверкой целостности. Оба контейнера работают от UID 1000 с отключёнными capabilities. Версии Python и пакетов задают `.python-version`, `pyproject.toml` и `uv.lock`.

## Проверка после изменений

1. Запустите только browser. Проверьте статус `healthy`, откройте noVNC и убедитесь, что окно Camoucat отображается.
2. Запустите worker с поиском и проследите за той же вкладкой в noVNC. После выхода worker повторите вызов с `--current`.
3. Проверьте аварийное отключение клиента на локальной странице с изменённым DOM, JavaScript-переменной, cookies, localStorage и sessionStorage. Сравните состояние и число запросов документа до и после нового подключения без навигации.
4. В тестовом сеансе сохраните страницу через SingleFile и проверьте наличие HTML-файла в `/home/browser/snapshots`.
5. Пересоздайте браузер в тестовом проекте через `docker compose -p experiment-test up -d --wait --force-recreate browser`. Проверьте наличие снимка. Посетите тот же origin и проверьте постоянные cookies и localStorage.
