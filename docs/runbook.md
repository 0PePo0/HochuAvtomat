# Запуск і відновлення сервісу

## Як запустити

У терміналі Linux із Docker на вільному порту 8000 виконайте

```bash
docker run -d --name expenses-011 -p 127.0.0.1:8000:8000 -e APP_ENV=production ghcr.io/0pepo0/hochuavtomat:v0.1.1
```

Docker виведе ідентифікатор контейнера. Для повторного запуску зупиненого контейнера виконайте `docker start expenses-011`.

## Як перевірити, що сервіс живий

```bash
curl -fsS http://127.0.0.1:8000/health
```

Очікуйте HTTP 200 і `{"status":"ok","version":"0.1.1"}`.

### Поточна версія з main

Для локальної діагностики в Linux із кореня репозиторію запустіть окремий процес на вільному порту. Виберіть нову назву файла, якщо попередній лог потрібен.

```bash
APP_ENV=local make run > service2.log 2>&1
```

У другому терміналі Linux виконайте

```bash
python3 tools/healthcheck.py http://127.0.0.1:8000
curl -fsS http://127.0.0.1:8000/metrics
```

У PowerShell запустіть сервіс з коду за [README](https://github.com/0PePo0/HochuAvtomat#запуск). Для запису журналу додайте `*> service2.log` до команди запуску. В іншому терміналі PowerShell із кореня проєкту виконайте

```powershell
.\.venv\Scripts\python.exe tools\healthcheck.py http://127.0.0.1:8000
Invoke-RestMethod http://127.0.0.1:8000/metrics
```

Очікуйте `/health HTTP 200` і код виходу 0. За відсутності відповіді або іншого статусу скрипт поверне 1. У метриках перевірте `errors_total`, `status_codes` та `duration_ms_p95`. [Цілі та бюджет помилок](slo.md) стосуються версії з коду. Образи 0.1.0 і 0.1.1 не містять цих метрик.

## Де логи

Застосунок із `main` пише JSON у стандартний вивід (stdout). За командою вище він потрапляє у `service2.log`. Скопіюйте `X-Request-ID` з відповіді клієнта і знайдіть той самий `request_id` у файлі.

```bash
grep '"level": "error"' service2.log | tail -10
```

За відсутності 5xx вивід порожній. Для контейнера 0.1.1 виконайте

```bash
docker logs --tail 50 expenses-011
```

Шукайте `Application startup complete` і `GET /health HTTP/1.1" 200 OK`. Якщо бачите `Змінна оточення APP_ENV не задана`, перевірте параметр `-e APP_ENV=production` у команді запуску.

## Як відкотити реліз

**Зупинка видалить записи з пам’яті.** Звільніть порт 8000.

```bash
docker stop expenses-011
```

Очікуйте `expenses-011`. Далі [запустіть попередній образ за інструкцією відкату](rollback.md#що-зробили) і перевірте `/health`. Очікуйте `{"status":"ok","version":"0.1.0"}`.

## Інцидент із відповідями 500 на GET /items

Спочатку збережіть журнал і перевірте список витрат. Успішний `/health` не гарантує, що список доступний. На Linux вкажіть поточний файл журналу замість `service2.log`, якщо назва відрізняється.

```bash
curl -fsS http://127.0.0.1:8000/metrics
grep '"status": 500' service2.log | tail -5
for i in 1 2 3 4 5 6 7 8 9; do curl -sS -o /dev/null -w '%{http_code}\n' http://127.0.0.1:8000/items; done
```

Якщо `errors_total` зростає, звірте `request_id`, час і клас винятку з трасуванням. Для `ZeroDivisionError` в `archive.py` після 90 секунд відключіть виклик `window.observe` та його імпорт у `storage.py` через PR, як у [відновленні](https://github.com/0PePo0/HochuAvtomat/pull/55).

Після перезапуску повторіть перевірку через 90 секунд. Очікуйте дев’ять відповідей 200 та незмінний `errors_total`. [Розбір інциденту](postmortems/2026-12-19-archive-window.md) містить час, причину та результати повторного навантаження.
