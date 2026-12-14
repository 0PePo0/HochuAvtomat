FROM python:3.12-slim

WORKDIR /app

# Код у src, а порт має бути доступним через мережу контейнера.
# Середовище APP_ENV передаємо під час запуску.
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src \
    APP_HOST=0.0.0.0

# Зміна обробників витрат не скидає кеш встановлених пакетів.
COPY requirements.txt ./
RUN pip install --no-cache-dir -r requirements.txt

# Застосунок зберігає дані в пам’яті. Йому вистачає читання коду.
RUN useradd --create-home --uid 1000 app
COPY src/ ./src/
USER app

# Точка входу читає хост і порт так само, як локальний запуск.
EXPOSE 8000
CMD ["python", "-m", "app"]
