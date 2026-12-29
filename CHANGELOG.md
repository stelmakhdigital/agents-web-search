# Changelog — agents-web-search

Адаптеры агентов для `@agents-web-search/core`. Формат — Keep a Changelog;
версии пакетов синхронизированы (`dsh`, `pi`; `contract` — внутренний,
private).

## [1.4.24] — 2026-12-29

### Исправлено

- Pi: обработчик `session_shutdown` возвращает promise очистки стека, чтобы Pi
  ждал закрытия браузерных сессий и хранилища перед выходом или перезагрузкой
  сессии. Добавлен регресс-тест.

## [1.4.23] — 2026-12-20

### Обновлено

- `scripts/searxng/install.sh`: генератор `settings.yml` теперь пишет
  тюнингованную конфигурацию вместо дефолтов searxng, на которых поиск
  формально жив, но тонет в капчах и content-decoy и в висящих движках:
  `outgoing 2.0/0` (мёртвый движок не съедает коннект-гард плагина),
  dead/decoy-движки выключены, живые (патченный ddg, github, stackoverflow,
  askubuntu, mdn) — в категории `general` (запрос без категории видит
  только general). `secret_key` генерируется на месте — в репозитории
  эталон без секретов. Состав движков зависит от исходящего IP, помечен
  в конфиге как отправная точка (проверено с residential IP AS12668).

## [1.4.22] — 2026-12-20

### Добавлено

- Установщик SearXNG применяет локальный патч движка ddg (`POST→GET`):
  POST-эндпоинт `html.duckduckgo.com` отдаёт капчу почти на любом
  не-резидентском IP, GET на тот же `/html/` работает; патчер идемпотентен
  (`scripts/searxng/patches/ddg_get.py`), вызывается в `do_install`/`do_update`
  после каждого `checkout --detach`, при drift апстрима — WARN и эталонный
  diff для ручного переноса.

### Обновлено

- Ядро `@agents-web-search/core` перенесено на 1.5.6 (venдорный tarball
  пересобран): `browser.authProfiles` стал достижим из `browser_open` —
  без явного имени подключается первый конфигурированный storageState
  (ранее механизм был недостижим: инструмент передаёт пустые openOptions).

## [1.4.21] — 2026-12-09

### Обновлено

- Ядро `@agents-web-search/core` перенесено на 1.5.5 (venдорный tarball
  пересобран): гейт «ссылка открываема» доехал до кэша поиска (кэш-хит
  отдавал `sources` из хранилища как есть — в живом сторе так лежало 302
  строки в 108 поисках с `http:///go/v1/<token>`, и они уходили модели до
  истечения TTL) и до ответа движка (провайдерные API пишут `url` из JSON
  прямо в `SearchSource`; движок, ответивший только мусором, выигрывал
  раунд и перекрывал остальные движки).

## [1.4.20] — 2026-12-08

### Обновлено

- Ядро `@agents-web-search/core` перенумеровано на 1.5.4 (venдорный tarball
  пересобран): результаты SERP больше не отдают ссылки с потерянным authority
  — DuckDuckGo в дикой природе отдаёт обёртку `http:///go/v1/<token>`, а
  WHATWG-парсер её не отклоняет, а «чинит», приняв следующий сегмент пути за
  хост (`http://go/v1/…`), и мусор доезжал до модели.

### Исправлено

- SearXNG: адрес инстанса больше не дублируется в юните/plist — раннер
  биндится из `settings.yml`, `status`/`doctor` берут адрес оттуда же, перенос
  порта — `SEARXNG_PORT=… install.sh` плюс `providers.searxng.endpoint` в
  `web-search.json`.
- Автозапуск SearXNG не шлёт SIGTERM живому инстансу: форс
  (`restart`/`kickstart -k`) только когда бюджет загрузки истёк в тишине.
- `scripts/update-core-readme-pins.sh` работает и на BSD sed (на macOS режим
  записи молча падал — из-за этого пины версии адаптера в README ядра отстали
  и `ci` адаптеров был красным с релиза 1.4.19).
- Юнит-тесты pi-адаптера больше не трогают живую машину: `session_start`
  строил стек с дефолтной цепочкой и через автозапуск перезапускал локальный
  SearXNG; конфиг `vitest` глушит `PI_YOLO` из оболочки (с `pi --yolo`
  проверки fail-closed молча проверяли «разрешено»).

## [1.4.19] — 2026-11-29

### Обновлено

- Ядро `@agents-web-search/core` перенумеровано на 1.5.3 (venдорный tarball
  пересобран): браузер больше не падал на вызове, следующем за `navigate`,
  на сайтах с клиентским редиректом сразу после `load` (wildberries.ru
  дописывает `&__rr=1`) — «Execution context was destroyed». Теперь
  `browser_navigate` ждёт стабилизации URL после goto, `browser_evaluate`
  делает один повтор на destroyed context, а SSRF re-check финального URL
  накрывает и клиентские редиректы.

## [1.4.18] — 2026-11-28

### Обновлено

- Ядро `@agents-web-search/core` перенумеровано на 1.5.2 (venдорный tarball
  пересобран): локальный движок (SearXNG/Ollama на loopback) больше не
  выпадает из цепочки на весь публичный backoff — после `fetch failed` или
  таймаута коннекта он охлаждался на `base * 2^n` до часа, и поиск шёл только
  через ddg/bing, которые чаще отдают bot challenge. У локальных движков
  теперь 1 с база и 5 с потолок, публичные сохраняют настроенный backoff.

### Добавлено

- Browser-действия в автономном режиме: `pi --yolo` (расширение `yolo` из
  pi-extensions, оно же выставляет `PI_YOLO=1` в окружении процесса)
  разрешает confirm-гейт без диалога — включая ветку «нет UI», которая раньше
  всегда отказывала. Нужны для Orca-автоматизаций и CI. SSRF-блок-лист и
  `browser.allowedHosts` yolo не трогает.

## [1.4.17] — 2026-11-20

### Обновлено

- Ядро `@agents-web-search/core` перенумеровано на 1.5.1 (venдорный tarball
  пересобран): SSRF-блок-лист пополнился 100.64.0.0/10 (CGNAT/Tailscale),
  198.18.0.0/15, 224.0.0.0/4, 240.0.0.0/4; ключ кэша поиска учитывает
  maxResults; recordSearch вернул searchId при upsert; доки ядра стали
  честнее про trustEnvProxy/DNS-rebinding/redirect-ходы браузера.

### Исправлено

- SearXNG `install.sh update`: `git ls-remote` выполняется с `-C "$SRC"`
  (раньше брал origin текущей директории и падал из любого git-каталога).
- Путь systemd-user-юнита в install.sh уважает `XDG_CONFIG_HOME` (совпал с
  searxng-health.ts; раньше при заданном XDG установка падала на
  `systemctl --user enable`).
- `settings.yml` с secret_key пишется с правами 600.
- Bootstrap LaunchAgent: 8 ретраев и финальная проверка `launchctl print`
  с дозагрузкой — при медленной выгрузке старого job сервис больше не
  остаётся выгруженным.
- `identity.version` адаптера читается из package.json (раньше хардкод
  кочевал по релизам вручную и мог врать в User-Agent).
- tmp-файл guard-state с pid (два процесса не затирают друг друга).
- Добавлен контракт-тест констант `install.sh` ↔ `searxng-health.ts`
  (label, unit, plist, XDG-путь, host/port); `pack:core` поддерживает
  `CORE_DIR` для не-соседнего расположения репо ядра.

## [1.4.16] — 2026-11-20

### Добавлено

- **SearXNG на macOS нативно**: install-скрипт определяет ОС и ставит
  инстанс в сервис-менеджер — systemd user unit на Linux, LaunchAgent
  (`com.agents-web-search.searxng`, старт по логину, KeepAlive) на macOS;
  `status`/`doctor`/`uninstall`/`update` работают с обоими.
- Автозапуск мёртвого инстанса на macOS: `launchctl bootstrap` +
  `kickstart -k` с ретраями на гонку bootout/bootstrap (успешный bootstrap
  считается стартом — RunAtLoad).

### Исправлено

- Таймаут ожидания холодного старта поднят с 15 с до 30 с: регистрация
  движков searx на venv занимает до 30 с, автозапуск ложно падал в
  `failed` при поднимающемся инстансе.
- Формулировки health-check/подсказок: «systemd» → «сервис-менеджер
  (systemd unit / LaunchAgent)».
- version: root и `@agents-web-search/pi` → `1.4.16` (+ identity pi);
  пины установки → `@v1.4.16`.

## [1.4.15] — 2026-11-21

### Изменено

- Ядро 1.5.0 — антибот-гигиена браузера из коробки: `navigator.webdriver`
  снимается флагом запуска, user-agent строится из реальной версии сборки
  (без токена `HeadlessChrome`), headless ходит полным Chromium в
  new-headless с автооткатом на shell. Headless-запуск Авито больше не
  упирается в «Доступ ограничен».
- Новые опции `browser.headlessMode` / `browser.userAgent` /
  `browser.launchArgs` (пробрасываются в ядро как есть).
- version: root и `@agents-web-search/pi` → `1.4.15` (+ identity pi); пины
  установки и пины ядра → `@v1.4.15`.

## [1.4.14] — 2026-11-20

### Added

- **`/web-search-setup`** — одна команда доустанавливает всё, что ставится
  без root: бинарник Chromium (idempotent-скрипт адаптера) и локальный
  SearXNG (venv + systemd user unit) — только если движок в цепочке, а юнит
  никогда не ставился; установленный-but-mёртвый юнит стартует через
  systemd, без переустановки. Root-слой (системные библиотеки) не выполняется
  никогда — в отчёте печатается команда под дистрибутив.
- **`browser.autoDownload`** (default true): readiness на startup находит
  «playwright есть, бинарника нет» — скачивание Chromium уходит в фон
  (`installChromium` из ядра 1.4.0: домашний кэш, без прав, идемпотентно),
  результат — notify + запись в сессионный лог; при успехе повторный probe,
  если остались только библиотеки — warning с их дистрибутивной командой.
- Warning'и настроенческих проблем содержат полные абсолютные пути скриптов
  установки (copy-paste-ready `bash ~/.pi/agent/git/.../scripts/browser/install.sh`).

### Изменено

- ядро 1.4.0: `installChromium()`, дистрибутивно-точные hints
  (`/etc/os-release` → apt/dnf/pacman/apk).
- version: root и `@agents-web-search/pi` → `1.4.14` (+ identity pi); пины
  установки и пины ядра → `@v1.4.14`.

### Тесты

- `browser-autodownload.test.ts` (mock installer, 4 сценария),
  `setup-command.test.ts` (7 вет orchestration), config strip; probe-тест
  закреплён на `autoDownload: false`, чтобы тестовые прогоны никогда не
  качали браузеры.

## [1.4.13] — 2026-11-19

### Fixed

- `packages/dsh` (1.0.3): фильтры инструментов `platforms.enabled` и
  `history.{history,cacheClear,stats}` были мёртвым конфигом — схема принимала,
  хост игнорировал, `web_platform_search`/`web_history`/`web_cache_clear`/
  `web_search_stats` регистрировались всегда. Теперь `false` действительно
  снимает регистрацию (зеркало pi-адаптера, общий тест на четыре флага).

### Изменено

- version: root и `@agents-web-search/pi` → `1.4.13` (+ identity pi); пины
  установки и пины ядра → `@v1.4.13`.

## [1.4.12] — 2026-11-18

Ядро 1.3.1: `browserReadiness()` теперь ловит и случай «бинарник есть, а
системных библиотек нет» (голый Linux без libnss3/libnspr4/libasound):
разбирает `ldd` без запуска браузера и выдаёт hint со списком библиотек и
командами `npx playwright install --with-deps chromium` / apt. На
`session_start` пользователь сразу видит точное лечение вместо
непонятной ошибки запуска позже.

### Изменено

- vendor: `agents-web-search-core-1.3.1.tgz`.
- version: root и `@agents-web-search/pi` → `1.4.12` (+ identity pi); пины
  установки и пины ядра → `@v1.4.12`.

## [1.4.11] — 2026-11-07

Автозапуск локального SearXNG: мёртвый loopback-инстанс поднимается через
systemd-user unit прямо на старте сессии.

### Добавлено

- `packages/pi`: настройка `searxng.autostart` (по умолчанию `true`). Если
  health-check на `session_start` нашёл инстанс мёртвым, адаптер выполняет
  `systemctl --user start searxng.service` (идемпотентно) и опрашивает
  `/healthz` до 15 с в фоне; успех — одно info-уведомление, без пометки про
  fallback. Попытка пропускается молча, если unit-файла нет (не
  устанавливали / нет systemd), endpoint удалённый или настройка выключена;
  текст «автозапуск через systemd не помог» появляется только после реальной
  неудачной попытки.
- `startLocalSearxng()` в `searxng-health.ts` (результат `up | skipped |
  failed`); живая проверка — `LIVE_AUTOSTART=1 vitest run
  test/searxng-autostart.live.test.ts` (gated, вне CI).
- version: root и `@agents-web-search/pi` → `1.4.11` (+ identity pi); пины
  ядра обновлены.

## [1.4.10] — 2026-11-07

Рефакторинг по итогам скаут-ревью обоих пакетов; ядро 1.3.0 (вендор
`agents-web-search-core-1.3.0.tgz`) с фиксами markdown/browser/history и
параллельным multi-query `web_search`.

### Изменено

- `packages/pi`: guard-state вынесен в `src/guard-state.ts` (атомарная
  запись, чтение, `hasSessionHistory` вместо IIFE в `session_start`);
  `host.ts` 553 → 524 строк, fs-импорты сокращены до debug-лога.
- `packages/dsh`: маппинг провайдеров без двойного вызова `providerBlock`
  (было 24 вызова вместо 12), общий хелпер `str()` поднят в модульный
  скоуп.
- `packages/pi` + `packages/dsh`: локальные копии `CONCURRENT_TOOLS` и
  `JsonSchemaNode` удалены — общий источник в ядре (`CONCURRENT_TOOLS`,
  `JsonSchemaNode`, type-only импорт схемы) — политика параллелизма и
  форма схемы больше не могут разъехаться между хостами.
- version: root и `@agents-web-search/pi` → `1.4.10` (+ identity pi); пины
  ядра → `@v1.4.10`.

## [1.4.9] — 2026-11-07

Ядро 1.2.0: in-memory page cache (LRU 50, TTL = `fetch.cacheTtlMs`) перед
SQLite-store — повторные `web_fetch`/`get_search_content` в сессии без
обращения к store; `web_cache_clear` чистит и его. CI: проверка, что пины
установки в README ядра совпадают с версией адаптера (шаг с `--check`).
Vendor — `agents-web-search-core-1.2.0.tgz`.

### Изменено

- version: root и `@agents-web-search/pi` → `1.4.9` (+ identity pi); пины
  в README ядра → `@v1.4.9`.
- CI: новый шаг «Check core README pins match the adapter version» —
  `scripts/update-core-readme-pins.sh --check` (без записей; падает при
  устаревших пинах).

## [1.4.8] — 2026-11-07

Браузерный модуль — из коробки: включён по умолчанию, с проверкой
готовности и установочным скриптом. Исправлен CI адаптеров (типы в тарболле
ядра + tsconfig-paths под GH-лейаут; падал с 2026-09-29). Vendor ядра —
`agents-web-search-core-1.1.1.tgz` (d.ts в пакете, `browserReadiness()`).

### Изменено

- `packages/pi`: браузерный модуль включён по умолчанию
  (`browser.enabled` — true, явная настройка всегда старше); 8 `browser_*`
  инструментов регистрируются сразу, playwright деградирует с понятным
  `BROWSER_UNAVAILABLE` при отсутствии.
- CI: actions/checkout@v5 + setup-node@v5; tsconfig-paths всех пакетов
  получили второй кандидат под GH-Actions sibling-лейаут
  (`../../core-web-search/src`) — фикс падения `Build` с implicit-any
  каскадом.
- version: root и `@agents-web-search/pi` → `1.4.8` (+ identity pi).

### Добавлено

- `packages/pi`: на `session_start` (startup, без субагентов) проверяется
  готовность браузера (`browserReadiness()` ядра): playwright отсутствует
  или Chromium не скачан — одно предупреждение с точной командой лечения +
  запись сессии `web-search-browser-setup`; без запуска браузера, скачиваний
  и блокировки старта.
- `scripts/browser/install.sh` — скачивание Chromium версией playwright
  установленного адаптера (install/status); `status` читает
  `browserReadiness()` ядра.

## [1.4.7] — 2026-11-07

Правки из ревью: единый источник правды конфига, видимость health-check
для модели, диагностика движков, атомарность guard-state, пин SearXNG,
автообновление пинов доков. Vendor ядра — `agents-web-search-core-1.1.0.tgz`
(core: web_search_stats с состоянием движков, fuse-тесты, без
`extended.contentCache`, версия 1.1.0).

### Изменено

- `packages/pi`: конфиг теперь наследует `CoreConfig` (единый источник
  правды) — любой ключ ядра доступен в `web-search.json` без правок
  адаптера; Pi-only остался блок `history`. Легаси-поля pre-1.4.7
  (`search.storePath`, `search.embedEndpoint`/`embedModel`) нормализуются
  при загрузке; core-поля при конфликте старше. Дрейф ликвидирован:
  `search.embed.timeoutMs` и прочие ключи ядра больше не терялись.
- `packages/pi`: `HostAdapter.log` больше не no-op — при
  `WEB_SEARCH_DEBUG=1` структурные строки поиска/фетча пишутся в
  `<agentDir>/web-search/log.txt`.
- `packages/pi`: запись `guard-state.json` атомарна (tmp + rename) — файл
  общий с pi-extensions, параллельные процессы больше не могут оставить
  битый JSON.
- `packages/dsh`: дефолт `search.engines` и бандл-пин
  `local-web.cordis.yml` приведены к цепочке ядра
  (`searxng, ddg, bing`); версия пакета 1.0.2.
- `scripts/searxng/install.sh`: исходник пинится на конкретный коммит
  (`PINNED_REF`; свежий мастер — через `update`, он резолвит master через
  `git ls-remote` и ходит fetch по SHA); новые режимы `doctor` (полная
  проверка окружения и инстанса) и `linger` (автостарт юнита после ребута;
  в `status` добавлено предупреждение о выключенном linger).
- `scripts/update-core-readme-pins.sh` — обновляет пины
  `agents-web-search.git@vX.Y.Z` в README ядра до текущей версии
  (закрывает ручные коммиты вида «Доки: пин установки адаптеров»).
- version: root и `@agents-web-search/pi` → `1.4.7` (+ identity pi).

### Добавлено

- `packages/pi`: при мёртвом SearXNG модель получает объяснение — первый
  результат `web_search` сессии содержит note о fallback на ddg/bing;
  факт падения инстанса фиксируется записью сессии
  `web-search-searxng-down` (persist, вне LLM-контекста).

### Обновлено

- `.vendor/agents-web-search-core-1.1.0.tgz` пересобран из
  core-web-search@master (1.1.0).

## [1.4.6] — 2026-11-07

Автозапуск локального SearXNG: установочный скрипт (native venv + systemd
user unit, без docker) и health-check на старте сессии. Vendor ядра
пересобран (core: SearXNG первым в дефолтной цепочке `searxng, ddg, bing`,
быстрый отказ, чистка boilerplate HTTP-движков, экспорт
`SEARXNG_DEFAULT_ENDPOINT`).

### Добавлено

- `scripts/searxng/install.sh` (идемпотентный; `install`/`update`/
  `uninstall`/`status`): venv в `~/.pi/agent/web-search/searxng/venv`,
  движок из официального git-репозитория (PyPI-пакет `searxng` —
  посторонний MCP-сервер, не используется), минимальный `settings.yml`
  (JSON API, limiter off, bind 127.0.0.1:8080), systemd user unit
  `searxng.service` (waitress WSGI). Fallback-каскад создания venv:
  ensurepip → virtualenv → get-pip.py.
- `packages/pi`: health-check на `session_start` (reason `startup`, один
  раз на процесс, без субагентских процессов): GET `{endpoint}/healthz`,
  таймаут 800 мс, fire-and-forget — старт сессии не блокируется. Мёртвый
  инстанс — одно предупреждение с endpoint и подсказкой install-скрипта.
  Не выполняется при `searxng` вне `search.engines`; endpoint — из
  `providers.searxng.endpoint` или `SEARXNG_DEFAULT_ENDPOINT` ядра.
- version: root и `@agents-web-search/pi` → `1.4.6` (+ identity pi).
  Доки: корневой README и `packages/pi/README.md` — раздел SearXNG.

### Изменено

- `.vendor/agents-web-search-core-1.0.0.tgz` пересобран из
  core-web-search@master (см. выше).
- `packages/dsh/test/host.test.ts`: дефолтная цепочка `['searxng','ddg','bing']`.

## [1.4.5] — 2026-09-30

`/browser-guard:ssrf` — сессионный тумблер SSRF-гарда браузера (разрешить/
заблокировать private/reserved адреса: LAN, 127.0.0.1), с той же
персистентностью, что у остальных guard-тумблеров.

### Добавлено

- `packages/pi`: команда `/browser-guard:ssrf` — переключает SSRF-гард в
  рантайме (core-поле `allowPrivateNetworks` мутируется на живом browser-
  session, будущие сессии штампуются обёрткой `open()`; config-значение
  `browser.allowPrivateNetworks` остаётся дефолтом для новых сессий).
  Состояние персистентно в `guard-state.json` (ключ `browser-guard.ssr`):
  переживает `/reload` и `pi -c`; новая сессия (pi) сбрасывается в
  config-значение. Бейдж ` 🔓 SSRF OFF ` в футере. Браузерный модуль
  выключен — warning без изменения состояния.
- version: root и `@agents-web-search/pi` → `1.4.5` (+ identity pi).
  Доки: pi README (секция SSRF guard).

## [1.4.0] — 2026-09-29

Персистентность toggle'ов browser-guard (синхронно с pi-extensions 0.5.0).

### Изменено

- `packages/pi`: состояние `/browser-guard` и `/browser-guard:click`
  персистентно — общий файл `~/.pi/agent/guard-state.json` (тот же файл и
  формат ключа, что у bash-guard/dir-guard из pi-extensions). Переживает
  reload и перезапуск сессии. Процессы субагентов файл сознательно не
  читают — всегда fresh-включённый гейт (fail-safe).
- `packages/pi`: `session_start` синхронизирует бейдж при любой причине
  (включая "reload") из восстановленного состояния.
- version: root и `@agents-web-search/pi` → `1.4.0` (+ identity pi).
  Доки: пин git-установки `@v1.3.0` → `@v1.4.0` (README EN/RU, pi README,
  docstring entry).

## [1.3.0] — 2026-09-29

Нейминг тонких toggle-команд в именнованном формате (единый паттерн
`<guard>:<суб-операция>`, синхронно с pi-extensions: `/bash-guard-rm` →
`/bash-guard:rm`).

### Изменено

- `packages/pi`: команда `/browser-guard-click` переименована в
  `/browser-guard:click` (поведение без изменений; старое имя не
  поддерживается). Доки: pi README.
- version: root и `@agents-web-search/pi` → `1.3.0` (+ identity pi).
  Доки: пин git-установки `@v1.2.0` → `@v1.3.0` (README EN/RU, pi README,
  docstring entry).

## [1.2.0] — 2026-09-29

Тонкий toggle подтверждений click/type (по паттерну bash-guard-rm).

### Добавлено

- `packages/pi`: команда `/browser-guard-click` — сессионный toggle:
  `browser_click`/`browser_type` выполняются без диалога, при этом
  `browser_navigate`/`browser_evaluate` продолжают спрашивать. Бейдж в
  футере `🖱 C/T OFF`. Имеет смысл при `browser.approval: "all"`
  (политика `navigate` click/type и так не гейтит); fail-closed без диалогового
  UI не ослабляется. Состояние in-memory (per-session).
- `packages/pi`: тесты (click/type мимо гейта, navigate продолжает спрашивать,
  бейдж, fail-closed без UI).

### Изменено

- version: root и `@agents-web-search/pi` → `1.2.0` (+ identity pi).
  Доки: пин git-установки `@v1.1.0` → `@v1.2.0` (README EN/RU, pi README,
  docstring entry).

## [1.1.0] — 2026-09-29

Сессионный toggle подтверждения браузерных действий (browser-guard)
в Pi-адаптере — по конвенции bash-guard/dir-guard из pi-extensions.

### Добавлено

- `packages/pi`: команда `/browser-guard` — переключает подтверждения
  браузерных действий (`ctx.ui.confirm`) на текущую сессию: выключил →
  гейт пропускает без диалога (включая режимы без UI), включил → fail-closed
  возвращается. Бейдж в футере `🌐 BR OFF` при выключенном гейте.
- `packages/pi`: флаг `--browser-guard-off` — старт сессии сразу в режиме
  без подтверждений (бейдж ставится на `session_start`/startup).
- Состояние toggle — в памяти процесса (per-session, не персистент);
  процессы субагентов получают свежий включённый гейт.
- `packages/pi`: тесты toggle (вкл/выкл, бейдж, флаг, fail-closed по
  умолчанию, resume не трогает состояние).

### Изменено

- version: root `@agents-web-search/adapters` и `@agents-web-search/pi` →
  `1.1.0` (+ identity pi). `@agents-web-search/dsh`/`contract` без
  изменений (1.0.1). Доки: пин git-установки `@v1.0.2` → `@v1.1.0`
  (README EN/RU, pi README, docstring entry).

## [1.0.2] — 2026-09-21

Исправлен «кривой» нейминг Pi-расширения при git-установке (фидбэк
пользователя 2026-09-21): entry `pi.extensions` указывал на каталог с
генеральным именем `extensions`, и расширение идентифицировалось как
`…/packages/pi/extensions`. Каталог переименован в
`packages/pi/agents-web-search` (каноничное имя расширения, совпадает с
dev-конвенцией Pi `~/.pi/agent/extensions/agents-web-search/`).

### Изменено

- `packages/pi/extensions/` → `packages/pi/agents-web-search/`
  (`git mv`; манифесты root + `packages/pi/package.json`
  (`main`/`pi.extensions`/`files`), tsconfig, тесты, README).
- version: root `@agents-web-search/adapters` и `@agents-web-search/pi` →
  `1.0.2` (+ identity pi). `@agents-web-search/dsh`/`contract` без
  изменений — остаются 1.0.1.

## [1.0.1] — 2026-09-21

Git-канал дистрибуции (решение пользователя 2026-09-21: пакеты **не
публикуются в npm**; имена `@agents-web-search/*` сохранены как
идентификаторы).

### Добавлено

- Корневой `package.json` → установочный пакет
  `@agents-web-search/adapters`: DSH-плагин (`main:
  packages/dsh/lib/index.js` + `dsh.bundle.patch`) и Pi-extension
  (`pi.extensions: packages/pi/extensions`) в одном пакете.
- Self-contained клон: pinned core-тарбол (`.vendor/`) и предсобраный
  DSH-бандл (`packages/dsh/lib/`) в git — установка офлайн.
- Установка: Pi — одна команда из git
  (`pi install https://github.com/stelmakhdigital/agents-web-search.git@v1.0.1`
  — Pi сам клонирует и делает `npm install`); DSH — клон +
  `dsh plugin add file:<клон>/packages/dsh` (pnpm git-спец не работает:
  pnpm резолвит `file:` внутри git-пакета относительно проекта-потребителя
  — проверено на pnpm 11.7). E2E: свежий клон из GitHub → DSH
  `--dump-config` (seam pinned, без DUPLICATE/AMBIGUOUS) + Pi-инструмент
  через mock LLM.

### Изменено

- `@agents-web-search/contract` (devDep dsh/pi): `workspace:*` →
  `file:../contract` (npm-совместимость git-установки; npm не парсит
  pnpm-протокол `workspace:`).
- Корневой `package.json`: удалён `workspaces` (npm при git-установке
  строил ideal tree по workspace-пакетам и падал в arborist; pnpm читает
  `pnpm-workspace.yaml`, dev-файл не затронут); peer-зависимости
  (`@deepseek-ai/*`, `@earendil-works/pi-coding-agent`) —
  `peerDependenciesMeta: optional` (их даёт хост).
- identity-версии адаптеров: `1.0.1`.

## [1.0.0] — 2026-09-21

Первый стабильный релиз адаптеров (фазы 4–7). Требуемая версия core:
`@agents-web-search/core@^1.0.0` (exact-пин 1.0.0 до появления v1.x-патчей).

### Добавлено (с 0.1.0)

- **DSH-адаптер**: extended fetch-маппинг в конфиг (PDF/YouTube/GitHub/
  curator), `HostAdapter.llm` (DeepSeek chat-completions, env
  `DEEPSEEK_API_KEY`), браузерные инструменты (`browser_*`) при
  `browser.enabled`.
- **Pi-адаптер**: LLM через `ctx.modelRegistry.complete` (последний
  tool-exec context), браузерные инструменты, конфиг
  `~/.pi/agent/web-search.json`.
- **CI (6.1)**: node 22; core checkout → `npm pack` → `.vendor` →
  `pnpm install --no-frozen-lockfile` → `pnpm -r run
  build/typecheck/test`; `typecheck:host` — только локально (нужен полный
  DSH checkout), в CI не входит.
- **Несовместимости (6.4)**: DSH `WEB_DUPLICATE_PROVIDER` — точное
  actionable-сообщение (реальный триггер — double-install плагина;
  built-in web-пакеты не конфликтуют: разные provider ids + pin снимает
  `WEB_PROVIDER_AMBIGUOUS`); Pi tool-name conflict — fail-fast при старте
  (проверено E2E, Pi 0.86.0); core double-install — безопасен.
- **README (7.1)**: EN + RU — установка (DSH: `dsh plugin add npm:/file:`;
  Pi: `pi install npm:/-l`), «как написать свой адаптер» (HostAdapter),
  несовместимости; DSH-пакет README: секция Install.

### Изменено

- DSH-адаптер: сообщение о `WEB_DUPLICATE_PROVIDER` исправлено (было
  неточное «mutually exclusive with built-in» — built-in не конфликтуют).
- README пакета `dsh`: исправлено устаревшее 6.4-заявление.

### Тесты и качество

- `dsh` 49/49 (37 + 12 контракт), `pi` 50/50 (38 + 12 контракт),
  `contract` 14/14 (self-check на фейк-харнессе).
- E2E-дым (6.2): реальная установка в DSH-профиль (`dsh plugin add`,
  `--dump-config`, boot Web UI 127.0.0.1:3180) и в Pi
  (`pi install` + tool-call через mock LLM).

## [0.1.0] — 2026-09-20

Начальная версия (фаза 4): `@agents-web-search/dsh` (cordis-плагин: seam-
провайдеры `multi`/`cached-http`, инструменты, settings-секция, local-
overlay-пин), `@agents-web-search/pi` (extension: `pi.registerTool` +
typebox + truncate 50KB/2000 строк), `packages/contract` (внутренний
контракт `runHostContractTests`, 12 проверок HostAdapter).
