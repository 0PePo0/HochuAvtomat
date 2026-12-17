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

## Де логи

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
