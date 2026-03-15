FROM python:3.11-slim

WORKDIR /app

# Зависимости системы для matplotlib и psycopg2
RUN apt-get update && apt-get install -y \
    gcc \
    libpq-dev \
    libfreetype6-dev \
    libpng-dev \
    && rm -rf /var/lib/apt/lists/*

# Копируем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем исходный код
COPY . .

# Создаём директорию для логов
RUN mkdir -p logs

# Запуск
CMD ["python", "main.py"]
