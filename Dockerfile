FROM python:3.11-slim

WORKDIR /app

RUN apt-get update && apt-get install -y \
    gcc \
    libsqlite3-dev \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY . .

# Create directory for iCloud cookies
RUN mkdir -p /app/icloud_sessions

# Mount point for QuMagie DB and Photo library
# Expected volumes:
# - /shared/icloud_sessions:/app/icloud_sessions
# - /share/CACHEDEV1_DATA:/share/CACHEDEV1_DATA

EXPOSE 8000

CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
