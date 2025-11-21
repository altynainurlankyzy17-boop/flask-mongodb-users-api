# ----------------------------------------------------------------------
# СТАДИЯ 1: builder (Сборка и установка зависимостей)
# ----------------------------------------------------------------------
FROM python:3.9-slim AS builder

# Устанавливаем необходимые системные зависимости (curl для Health Check)
RUN apt-get update && \
    apt-get install -y --no-install-recommends curl && \
    rm -rf /var/lib/apt/lists/*

# Создаем рабочую директорию
WORKDIR /app

# Копируем файл зависимостей
COPY requirements.txt .

# Устанавливаем зависимости
# ВНИМАНИЕ: Если вы используете пакеты, требующие компиляции,
# вам может понадобиться установить build-essential в этой стадии.
RUN pip install --no-cache-dir -r requirements.txt

# ----------------------------------------------------------------------
# СТАДИЯ 2: production (Финальный образ)
# Используем минимальный образ для продакшена.
# ----------------------------------------------------------------------
FROM python:3.9-slim

# Создаем рабочую директорию
WORKDIR /app

# 1. Копируем установленные Python-пакеты (библиотеки)
COPY --from=builder /usr/local/lib/python3.9/site-packages /usr/local/lib/python3.9/site-packages

# 2. Копируем исполняемые файлы (включая gunicorn)
# Это исправляет ошибку "gunicorn: executable file not found"
COPY --from=builder /usr/local/bin /usr/local/bin

# 3. Копируем CURL (необходим для HEALTHCHECK)
COPY --from=builder /usr/bin/curl /usr/bin/

# 4. Копируем исходный код приложения
COPY app.py .

# Указываем порт
EXPOSE 5000

# Инструкция Health Check (Проверка состояния)
# Проверяет эндпоинт /health каждые 30 секунд
HEALTHCHECK --interval=30s --timeout=3s --retries=3 \
  CMD curl --fail http://localhost:5000/health || exit 1

# Команда для запуска приложения
# Используем Gunicorn для надежной работы
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]