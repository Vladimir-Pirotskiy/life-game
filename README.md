# Life

Игра, которая превращает обычную жизнь в прокачку героя: ты пишешь или говоришь, что сделал, игра разбирает запись и начисляет опыт.

**Состояние: первая веб-версия.** Работают вход, экран «Сегодня», «Прогресс» и «Настройки». Агента, голоса, игры с людьми и терминальной игры пока нет: они есть только в макетах.

## Что задумано

- **Три поверхности:** игра в терминале, веб для компьютера и телефон.
- **Пять сфер:** здоровье, осознанность, деньги, эффективность, развитие. Цель — баланс, а не рекорд в одной сфере.
- **Без штрафов:** пропущенный день ничего не обнуляет.
- **Агент:** записи разбирает Claude, GPT или Gemini, по API-ключу или подписке. Можно говорить голосом. Без агента игра тоже работает, на простых правилах.
- **Три режима одной игры:** один, с друзьями (отряд до 6 человек), со всеми (недельная лига).
- **Приватность:** текст записей не видит никто. Любую сферу, квест или задачу можно скрыть от отряда.
- **Два языка:** русский и английский.

## Веб-версия

Сервер на Rust ([Topcoat](https://github.com/tokio-rs/topcoat)) отдаёт готовые страницы; в браузере работают только вход ([Clerk](https://clerk.com)) и элементы управления ([UI SDK](https://ui-sdk.dev)). Данные лежат в Postgres, в одной таблице записей: уровень, квесты и графики считаются из неё.

Что умеет:

- **Сегодня:** пишешь одной строкой, что сделал («попрыгал 12 минут и помедитировал 10»), игра делит строку на действия, относит каждое к сфере и начисляет опыт. Непонятую запись можно отнести к сфере вручную, последнюю запись — отменить.
- **Квесты:** квест дня (скакалка и медитация, +50 XP) и квест недели «Поиск работы» (четыре шага, +200 XP).
- **Прогресс:** календарь с кольцами сфер, сравнение сфер за 7 дней, опыт по дням, форма недель.
- **Настройки:** русский и английский, светлая и тёмная темы.

### Запуск у себя

Нужны Rust 1.99 (ставится сам по `rust-toolchain.toml`), [bun](https://bun.sh) и Postgres.

```
createdb life
bun install && bun run build:ui
cargo install topcoat-cli --version 0.11.0 --locked
cargo build --bin life && topcoat asset bundle --bin life
DATABASE_URL=postgres://localhost/life LIFE_DEV_USER=dev ./target/debug/life
```

Игра откроется на http://127.0.0.1:3000/app. `LIFE_DEV_USER` отключает вход и работает только в отладочной сборке; релизная сборка его не читает. Для настоящего входа заполни переменные из `.env.example`. После правок `web/app.ts` повтори `bun run build:ui`, после любой сборки — `topcoat asset bundle --bin life`.

Тесты: `cargo test` (нужен `openssl` в PATH: тесты входа делают себе временный ключ).

### Выкладка

Игра выкладывается на [Vercel](https://vercel.com) одной функцией на Rust (`api/app.rs`); сайт с макетами рядом с ней остаётся статическим. Достаточно импортировать репозиторий в Vercel: настройки лежат в `vercel.json`, а `build.sh` Vercel запускает сам перед сборкой функции.

Базу и вход проще всего подключить из маркетплейса Vercel: Neon (Storage, префикс переменных `DATABASE`) и Clerk. Они сами добавляют в проект нужные переменные, руками ничего вносить не надо.

На другом хостинге серверу нужны:

| Переменная | Что это |
|---|---|
| `DATABASE_URL` | строка подключения к Postgres, прямая, не через PgBouncer |
| `CLERK_PUBLISHABLE_KEY` | публичный ключ приложения Clerk |
| `APP_ORIGINS` | адреса, с которых открывается игра, через запятую |

Агент, который разбирает непонятные правилам записи, ходит в Vercel AI Gateway. На Vercel ему ничего не нужно: платформа даёт каждому запросу временный токен. На другом хостинге задай `AI_GATEWAY_API_KEY`; модель меняется переменной `LIFE_AGENT_MODEL` (по умолчанию `google/gemini-2.5-flash`: он входит в бесплатные 5 долларов AI Gateway в месяц, модели Claude — только за платный кредит). Без ключа игра, как раньше, просит выбрать сферу самому.

Игра — ещё и MCP-сервер по адресу `/mcp`: через него Claude записывает сделанное (инструмент `record`) и смотрит день игрока (`today`). Личная ссылка с ключом создаётся в Настройках → Claude; в базе хранится только SHA-256 ключа.

Таблицы сервер создаёт сам при старте. Ключи, которыми Clerk подписывает сессии, он скачивает у Clerk один раз при старте; чтобы обойтись без этого запроса, задай `CLERK_JWT_KEY` («JWKS Public Key» в формате PEM).

Тот же сервер собирается и в контейнер: `Dockerfile` (для Google Cloud Run есть `deploy/gcp.sh`).

## Макеты

Папка `mockups/canvas/project/` — 17 экранов в формате `.dc.html` и `canvas.json` с их раскладкой на холсте.

Экраны собираются скриптами на Python 3 без зависимостей:

```
cd mockups
for f in build2 build3 build4 build5 build6 build7 build8; do python3 $f.py; done
```

Четыре экрана (`CLI`, `CLI-Create`, `Herdr`, `Themes`) лежат готовыми файлами, скрипта для них нет.

Все имена, числа и названия на экранах — данные для примера.

## Деньги

Игра бесплатная и открытая целиком, включая онлайн. Платных функций нет. Проект живёт на донаты: GitHub Sponsors, Ko-fi и криптокошелёк. Ссылки появятся здесь, когда будут заведены аккаунты.

## Лицензия

[AGPL-3.0](LICENSE). Игрой можно пользоваться и менять её как угодно. Кто запускает изменённую версию как сервис для других людей, обязан открыть свой код.

---

# Life (English)

A game that turns everyday life into levelling up a hero: you type or say what you did, the game parses the entry and awards XP.

**Status: first web version.** Sign-in, Today, Progress and Settings work. The agent, voice, playing with others and the terminal game exist only as mockups so far.

The server is Rust ([Topcoat](https://github.com/tokio-rs/topcoat)) and renders whole pages; the browser runs only sign-in ([Clerk](https://clerk.com)) and controls ([UI SDK](https://ui-sdk.dev)). Data lives in Postgres. To run it locally: `createdb life`, `bun install && bun run build:ui`, `cargo install topcoat-cli --version 0.11.0 --locked`, `cargo build --bin life && topcoat asset bundle --bin life`, then `DATABASE_URL=postgres://localhost/life LIFE_DEV_USER=dev ./target/debug/life` and open http://127.0.0.1:3000/app. `LIFE_DEV_USER` skips sign-in and works in debug builds only. It deploys to Vercel as one Rust function (`api/app.rs`, `vercel.json`, `build.sh`) or as a container (`Dockerfile`); the variables are in `.env.example`.

- **Three surfaces:** a terminal game, a desktop web app and a phone app.
- **Five spheres:** health, mindfulness, money, efficiency, growth. The goal is balance.
- **No penalties:** a skipped day resets nothing.
- **Agent:** entries are parsed by Claude, GPT or Gemini, by API key or subscription, with voice input. The game also works without an agent.
- **Three modes of one game:** solo, with friends (a squad of up to 6), with everyone (a weekly league).
- **Privacy:** nobody sees the text of your entries. Any sphere, quest or task can be hidden from the squad.
- **Two languages:** Russian and English.

Mockups live in `mockups/canvas/project/`; build them with the Python 3 scripts in `mockups/` (no dependencies). All names and numbers on the screens are sample data.

**Money.** The whole game is free and open, online included. There are no paid features. The project runs on donations: GitHub Sponsors, Ko-fi and a crypto wallet. Links will appear here once the accounts exist.

**Licence.** [AGPL-3.0](LICENSE). Use and change the game freely. If you run a modified version as a service for other people, you must publish your code.
