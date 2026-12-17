# Відкат 0.1.1 на 0.1.0

## Що сталось

14 грудня 2026 року на Linux у GitHub Actions перевірили запуск трекера зі зміненим тегом. Заздалегідь завантажили `v0.1.0` для повернення. Образ `v0.1.1` Docker отримав з GHCR під час запуску.

```bash
docker run --rm -p 8000:8000 ghcr.io/0pepo0/hochuavtomat:v0.1.1
```

Контейнер завершився з кодом 3. [Журнал перевірки](https://github.com/0PePo0/HochuAvtomat/actions/runs/49397179172/job/152036837346) містить повний вивід.

<details>
<summary>Вивід Docker та Uvicorn із traceback</summary>

```text
Unable to find image 'ghcr.io/0pepo0/hochuavtomat:v0.1.1' locally
v0.1.1: Pulling from 0pepo0/hochuavtomat
6a23049f6a44: Pulling fs layer
9b7c8d898db3: Pulling fs layer
234a697cacc8: Pulling fs layer
5098d952e122: Pulling fs layer
9357c9badfa1: Pulling fs layer
fa219520c002: Download complete
6a23049f6a44: Download complete
234a697cacc8: Download complete
9357c9badfa1: Download complete
9b7c8d898db3: Download complete
234a697cacc8: Pull complete
9357c9badfa1: Pull complete
5098d952e122: Download complete
6a23049f6a44: Pull complete
9b7c8d898db3: Pull complete
5098d952e122: Pull complete
Digest: sha256:97ab6814a8bf5555c89f1fea762977e7e0f9fb88636ca6872cf670731a5fe4a9
Status: Downloaded newer image for ghcr.io/0pepo0/hochuavtomat:v0.1.1
Стартує Starter Service, оточення
INFO:     Started server process [1]
INFO:     Waiting for application startup.
ERROR:    Traceback (most recent call last):
  File "/usr/local/lib/python3.12/site-packages/starlette/routing.py", line 661, in lifespan
    async with self.lifespan_context(app) as maybe_state:
               ^^^^^^^^^^^^^^^^^^^^^^^^^^
  File "/usr/local/lib/python3.12/contextlib.py", line 210, in __aenter__
    return await anext(self.gen)
           ^^^^^^^^^^^^^^^^^^^^^
  File "/app/src/app/config.py", line 42, in lifespan
    raise RuntimeError(
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.

ERROR:    Application startup failed. Exiting.
```

</details>

## Як зрозуміли

Через 6,001 с після запуску перевірка знайшла в журналі рядок із причиною зупинки.

```text
RuntimeError: Змінна оточення APP_ENV не задана. Сервіс не стартує без неї: задайте APP_ENV в оточенні контейнера, наприклад APP_ENV=local.
```

Uvicorn запустив процес, але перевірка в `Settings.lifespan` зупинила застосунок до першого запиту. Тести API викликають обробники без проходження цього етапу запуску.

## Що зробили

Повернули попередню версію на тому самому порту.

```bash
docker run --rm -p 8000:8000 ghcr.io/0pepo0/hochuavtomat:v0.1.0
```

У другому терміналі перевірили версію і стан.

```bash
curl -fsS http://127.0.0.1:8000/health
```

```json
{"status":"ok","version":"0.1.0"}
```

Від старту 0.1.1 до успішної перевірки 0.1.0 минуло **7,366 с (0,123 хв)**. З них 1,365 с зайняло повернення після виявлення помилки. Час включає завантаження 0.1.1, а 0.1.0 вже була в кеші.

| Подія | Час UTC | Мітка в журналі, мс |
| --- | --- | ---: |
| Запуск 0.1.1 | 21:28:05.475 | 1797283685475 |
| Виявлено помилку APP_ENV | 21:28:11.476 | 1797283691476 |
| Отримано 200 OK від 0.1.0 | 21:28:12.841 | 1797283692841 |

Відкат повертає доступність сервісу. Записи в пам’яті попереднього процесу після зупинки втрачаються.

## Що далі

На машині перевірки зупинили 0.1.0 командою `docker stop`. У відкритому терміналі для цього достатньо `Ctrl+C`. На звільненому порту перевірили той самий образ 0.1.1 із заданим оточенням.

```bash
docker run --rm -p 8000:8000 -e APP_ENV=production ghcr.io/0pepo0/hochuavtomat:v0.1.1
```

Запит до `/health` повернув `{"status":"ok","version":"0.1.1"}`. У [README](https://github.com/0PePo0/HochuAvtomat#запуск-з-релізу) для швидкого запуску залишили перевірену команду з тегом `v0.1.0`. Для запуску коду з `main` задаємо `APP_ENV=local` під час розробки.

## Що зробили б інакше

Перед наступним випуском запускали б зібраний контейнер командою з інструкції та перевіряли б версію у відповіді `/health`. Для обов’язкових параметрів додали б окрему перевірку запуску з порожнім значенням, щоб одразу бачити, як оновлення вплине на чинні команди.
