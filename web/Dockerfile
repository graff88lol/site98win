
FROM python:3.9-slim

WORKDIR /app

# Копируем requirements и устанавливаем зависимости
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Копируем все файлы
COPY . .

# Убеждаемся что директория templates существует
RUN mkdir -p templates

EXPOSE 5000

CMD ["python", "app.py"]
