# Трекер спільних витрат

[![CI](https://github.com/0PePo0/HochuAvtomat/actions/workflows/ci.yml/badge.svg)](https://github.com/0PePo0/HochuAvtomat/actions/workflows/ci.yml)

## Призначення

Друзі або сусіди можуть вести спільний список покупок через HTTP API. Для кожної витрати є назва, опис і статус, а суму та частки учасників можна записати в описі. Список можна фільтрувати за статусом і сортувати за часом створення. Записи зберігаються в пам’яті до перезапуску, і кожен із доступом до API може їх змінювати.

## Вимоги

Оберіть один спосіб запуску. Версії нижче підходять для команд у цьому файлі.

| Спосіб | Що встановити |
| --- | --- |
| Готовий образ | Docker Engine 27+ з Linux-контейнерами або Docker Desktop 4.35+ |
| З коду на Linux або у WSL | Git 2, Python 3.12+ з `venv` і `pip`, GNU Make 4 та curl 8 |
| З коду у Windows | Git 2, PowerShell 5.1+, Python 3.12 з командою `py`, `venv` і `pip` |

Потрібні доступ до інтернету для першого запуску і вільний порт 8000. Для приватних записів використовуйте локальний запуск з коду.

## Запуск

### Запуск з релізу

Запустіть Docker і виконайте команду для версії 0.1.0. Docker опублікує порт на всіх мережевих інтерфейсах. Використовуйте тестові дані.

```bash
docker run --rm -p 8000:8000 ghcr.io/0pepo0/hochuavtomat:v0.1.0
```

Відкрийте [стан сервісу](http://127.0.0.1:8000/health). Очікувана відповідь `{"status":"ok","version":"0.1.0"}`. Для запуску 0.1.1 з обов’язковим `APP_ENV` дивіться [інструкцію для Docker](docs/runbook.md).

### З коду на Linux або у WSL

```bash
git clone https://github.com/0PePo0/HochuAvtomat.git
cd HochuAvtomat
export APP_ENV=local
make run
```

У GitHub Codespaces репозиторій уже відкритий. Виконайте тільки `export APP_ENV=local` і `make run`. У вкладці **Ports** біля порту 8000 виберіть **Open in Browser** та допишіть `/health` або `/docs` до отриманої адреси.

### З коду у Windows через VS Code

Відкрийте **Terminal → New Terminal** і виберіть PowerShell. Якщо термінал уже відкрито в клоні `HochuAvtomat`, пропустіть перші дві команди.

```powershell
git clone https://github.com/0PePo0/HochuAvtomat.git
Set-Location HochuAvtomat
py -3.12 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -e ".[dev]"
$env:APP_ENV = "local"
.\.venv\Scripts\python.exe -m app
```

Для повторного запуску з папки проєкту достатньо останніх двох команд.

### Перевірка запуску з коду

Дочекайтеся `Application startup complete`. Залиште термінал відкритим. У другому терміналі Linux виконайте команду нижче або відкрийте [на ПК сторінку /health](http://127.0.0.1:8000/health).

```bash
curl -fsS http://127.0.0.1:8000/health
```

Очікувана відповідь з `main` — `{"status":"ok","version":"0.1.1"}`. Для роботи із сервісом відкрийте [інтерфейс API](http://127.0.0.1:8000/docs). Виберіть **POST /items → Try it out**, вставте приклад і натисніть **Execute**.

```json
{"title":"Продукти на вечерю","description":"360 грн на трьох","status":"done"}
```

Після відповіді 201 відкрийте [закриті витрати від найновішої](http://127.0.0.1:8000/items?status=done&sort=-created_at). Для зміни та видалення запису використовуйте `PATCH` і `DELETE` за шляхом `/items/{item_id}`. Опис у `main` вміщує до 1000 символів. Довший текст повертає HTTP 422 без зміни записів.

У `main` запит [GET /items?q=квит](http://127.0.0.1:8000/items?q=квит) знаходить «Квитки на потяг» і «Два квитки в кіно». Пошук охоплює тільки назву й ігнорує регістр. Порожній `q` залишає список без змін. Наприклад, `GET /items?q=КВИТ&status=done&sort=-created_at` покаже закриті покупки з цим фрагментом від найновішої.

Щоб зупинити сервер, натисніть **Ctrl+C** у першому терміналі. Після цього порт звільниться, а записи зникнуть.

## Конфігурація

Під час запуску з коду можна зберегти `APP_ENV=local` у файлі `.env` в корені проєкту. Змінні термінала мають пріоритет. Орієнтуйтеся на [.env.example](.env.example), зберігайте власні ключі тільки локально й не додавайте `.env` до Git.

| Змінна | Призначення | Типове значення під час запуску з коду |
| --- | --- | --- |
| `APP_ENV` | Назва середовища | Обов’язкова з 0.1.1, у 0.1.0 — `local` |
| `APP_NAME` | Назва в документації API | `Starter Service` |
| `APP_HOST` | Адреса сервера | `127.0.0.1` |
| `APP_PORT` | Порт сервера | `8000` |
| `APP_LOG_LEVEL` | Рівень деталізації журналу | `info` |
| `APP_RELOAD` | Перезапуск після зміни коду | `0`, команда `make run` задає `1` |
| `INTERNAL_API_KEY` | Ключ для `GET /summary` у заголовку `X-Internal-Key` в гілці `main` | Порожнє значення вимикає зведення (503). Якщо ключ налаштовано, пропущений або хибний заголовок дає 401 |

## Тести

У корені репозиторію на Linux, WSL або в Codespaces виконайте обидві команди.

```bash
make test
make lint
```

У PowerShell після встановлення залежностей виконайте ті самі перевірки через Python.

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff format --check .
.\.venv\Scripts\python.exe -m ruff check .
```

У підсумку pytest має бути `passed` без помилок. Ruff підтвердить форматування й виведе `All checks passed!`.

## Документація

- [Сайт документації](https://0pepo0.github.io/HochuAvtomat/) і [вихідні файли в docs/](docs/)
- [Запуск, логи та відкат](docs/runbook.md)
- [Метрики та цілі доступності й швидкості](docs/slo.md)
- [Журнал змін](CHANGELOG.md) і [розбір відкату 0.1.1](docs/rollback.md)
