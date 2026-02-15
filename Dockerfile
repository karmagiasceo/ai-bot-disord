# Берем легкий образ питона
FROM python:3.11-slim

# Устанавливаем системные зависимости для работы со звуком и opus
RUN apt-get update && apt-get install -y --no-install-recommends \
    libopus-dev \
    libffi-dev \
    libsodium-dev \
    ffmpeg \
    && rm -rf /var/lib/apt/lists/*

# Создаем рабочую директорию
WORKDIR /app

# Сначала копируем зависимости (для кэширования слоев)
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем весь проект
COPY . .

# Запускаем нашего кабана
CMD ["python", "main.py"]