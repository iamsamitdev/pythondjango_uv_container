# Docker Python Django Application with UV
> การสร้างและรันแอปพลิเคชัน Python Django ด้วย Docker และ UV

## 🏗️ โครงสร้างโปรเจ็กต์

```
pythondjango-docker/
├── Dockerfile                  # Dockerfile สำหรับ Development
├── Dockerfile.prod             # Dockerfile สำหรับ Production (multi-stage)
├── docker-compose.yml          # สภาพแวดล้อม Development
├── docker-compose.prod.yml     # สภาพแวดล้อม Production
├── .dockerignore               # ไฟล์ Docker ignore
├── .env                        # Template สำหรับสภาพแวดล้อม Production
└── docker/
    ├── nginx/
    │   ├── nginx.conf          # การตั้งค่าหลัก Nginx
    │   └── default.conf        # การตั้งค่าไซต์ Nginx
    └── postgres/
        └── init.sql            # การเริ่มต้น PostgreSQL
```

### ขั้นตอนที่ 1: สร้างโฟลเดอร์โปรเจกต์
```bash
mkdir pythondjango-docker && cd pythondjango-docker
```

### ขั้นตอนที่ 2: สร้างโปรเจ็กต์ Django ด้วย UV กับ Docker
```bash
# for MacOS / Linux
docker run --rm -it \
  -v ${PWD}:/app \
  -p 8110:8000 \
  ghcr.io/astral-sh/uv:python3.13-alpine \
  sh -c "cd /app && uv init --python 3.13 && uv add django && uv sync && uv run django-admin startproject bookstore_project . && uv run manage.py startapp books_app && uv add psycopg python-decouple gunicorn && uv run manage.py runserver 0.0.0.0:8000"

# for Windows (PowerShell)
docker run --rm -it `
  -v ${PWD}:/app `
  -p 8110:8000 `
  ghcr.io/astral-sh/uv:python3.13-alpine `
  sh -c "cd /app && uv init --python 3.13 && uv add django && uv sync && uv run django-admin startproject bookstore_project . && uv run manage.py startapp books_app && uv add psycopg python-decouple gunicorn && uv run manage.py runserver 0.0.0.0:8000"

# for Windows (CMD)
docker run --rm -it ^
  -v %cd%:/app ^
  -p 8110:8000 ^
  ghcr.io/astral-sh/uv:python3.13-alpine ^
  sh -c "cd /app && uv init --python 3.13 && uv add django && uv sync && uv run django-admin startproject bookstore_project . && uv run manage.py startapp books_app && uv add psycopg python-decouple gunicorn && uv run manage.py runserver 0.0.0.0:8000"
```
ผลลัพธ์ใน `pyproject.toml`:
```toml
[project]
name = "django-uv"
version = "0.1.0"
requires-python = ">=3.13"
dependencies = [
    "django>=5.2.7",
    "psycopg>=3.2.12",
    "python-decouple>=3.8",
]

[dependency-groups]
dev = [
    "django-debug-toolbar>=6.0.0",
]
prod = [
    "gunicorn>=23.0.0",
]
```

เปิดเบราว์เซอร์และไปที่ `http://127.0.0.1:8110` เพื่อตรวจสอบว่าโปรเจ็กต์ Django ถูกสร้างขึ้นเรียบร้อยแล้ว

### ขั้นตอนที่ 3: สร้างไฟล์ .env
สร้างไฟล์ `.env` ในโฟลเดอร์หลักของโปรเจ็กต์

```env
# Django Settings
SECRET_KEY=your_secret_key_here
DEBUG=True
ALLOWED_HOSTS=localhost,127.0.0.1

# PostgreSQL Database Configuration
DB_ENGINE=django.db.backends.postgresql
DB_NAME=bookstoredb
DB_USER=postgres
DB_PASSWORD=123456
DB_HOST=pgdb
DB_PORT=5432
```

### ขั้นตอนที่ 4: สร้างไฟล์ Dockerfile
สร้างไฟล์ `Dockerfile` ในโฟลเดอร์หลักของโปรเจ็กต์:
```Dockerfile
# Base image with Python 3.13
FROM python:3.13-slim-bookworm

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    ca-certificates \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install uv - pin to specific version for reproducibility
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Set environment variables for uv
ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy

# Create app user
RUN groupadd --system app && \
    useradd --system --gid app --create-home app

# Set working directory
WORKDIR /app

# Change ownership of the app directory
RUN chown -R app:app /app

# Switch to non-root user
USER app

# Copy dependency files first (for better caching)
COPY --chown=app:app pyproject.toml uv.lock ./

# Install dependencies
RUN uv sync --locked --no-install-project

# Copy the rest of the application
COPY --chown=app:app . .

# Final sync to install the project itself
RUN uv sync --locked

# Expose port 8000
EXPOSE 8000

# Set the PATH to include the virtual environment
ENV PATH="/app/.venv/bin:$PATH"

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/ || exit 1

# Default command - can be overridden in docker-compose
CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
```

### ขั้นตอนที่ 5: สร้างไฟล์ docker-compose.yml
สร้างไฟล์ `docker-compose.yml` ในโฟลเดอร์หลักของโปรเจ็กต์:
```yaml
networks:
  bookstore_network:
    name: bookstore_network
    driver: bridge

services:
  # PostgreSQL Database
  pgdb:
    image: postgres:16-alpine
    container_name: pgdb
    restart: unless-stopped
    environment:
      POSTGRES_DB: bookstoredb
      POSTGRES_USER: postgres
      POSTGRES_PASSWORD: 123456
      POSTGRES_INITDB_ARGS: "--encoding=UTF-8"
    volumes:
      # Use named volume for database data (recommended for safety and performance)
      - ./postgres_data:/var/lib/postgresql/data
      # Bind mount for initialization scripts (easy to edit)
      - ./docker/postgres/init.sql:/docker-entrypoint-initdb.d/init.sql:ro
      # Optional: bind mount for easy database dumps during development
      # - ./docker/postgres/dumps:/dumps
    ports:
      - "5532:5432"
    networks:
      - bookstore_network
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U postgres -d bookstoredb"]
      interval: 30s
      timeout: 10s
      retries: 5

  # Django Web Application
  djangoweb:
    build:
      context: .
      dockerfile: Dockerfile
    container_name: djangoweb
    restart: unless-stopped
    ports:
      - "8110:8000"
    environment:
      # Django Settings
      SECRET_KEY: "your_secret_key_here"
      DEBUG: "True"
      ALLOWED_HOSTS: localhost,127.0.0.1,0.0.0.0
      STATIC_ROOT: /app/staticfiles
      
      # Database Configuration
      DB_ENGINE: django.db.backends.postgresql
      DB_NAME: bookstoredb
      DB_USER: postgres
      DB_PASSWORD: 123456
      DB_HOST: pgdb
      DB_PORT: 5432
    volumes:
      # Development volume mounts for live code changes
      - ./:/app
      # Preserve .venv directory in container
      - /app/.venv
    depends_on:
      pgdb:
        condition: service_healthy
    networks:
      - bookstore_network
    command: >
      sh -c "
        echo 'Waiting for database...' &&
        sleep 5 &&
        python manage.py migrate &&
        python manage.py runserver 0.0.0.0:8000
      "
```

### ขั้นตอนที่ 6: สร้างไฟล์ .dockerignore
สร้างไฟล์ `.dockerignore` ในโฟลเดอร์หลักของโปรเจ็กต์:

```
# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
*.egg-info/
dist/
build/

# Virtual Environment
.venv/
venv/
env/
ENV/

# Django
*.log
db.sqlite3
db.sqlite3-journal
media/
staticfiles/

# Environment
.env
.env.local

# IDE
.vscode/
.idea/
*.swp
*.swo
*~

# OS
.DS_Store
Thumbs.db

# Git
.git/
.gitignore

# Docker
Dockerfile*
docker-compose*.yml

# Database
postgres_data/
*.sql

# Documentation
README.md
*.md
```

### ขั้นตอนที่ 7: สร้างไฟล์ init.sql สำหรับการเริ่มต้นฐานข้อมูล
สร้างไฟล์ `docker/postgres/init.sql` ดังนี้:
```sql
-- PostgreSQL initialization script
-- This script runs when the database container starts for the first time

-- Create the database if it doesn't exist (usually handled by POSTGRES_DB env var)
-- CREATE DATABASE bookstoredjuv;

-- You can add additional initialization queries here
-- For example, creating additional users, extensions, etc.

-- Enable some useful extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pg_trgm";

-- Set timezone
SET timezone = 'UTC';
```

### ขั้นตอนที่ 8: แก้ไขการตั้งค่า Django สำหรับฐานข้อมูล
เปิดไฟล์ `bookstore_project/settings.py` และแก้ไขการตั้งค่าฐานข้อมูลเป็นดังนี้:
```python
import os
from decouple import config

# SECURITY WARNING: keep the secret key used in production secret!
# ดึงค่าจาก .env
SECRET_KEY = config('SECRET_KEY', default='your_secret_key_here')

# SECURITY WARNING: don't run with debug turned on in production!
DEBUG = config('DEBUG', default=True, cast=bool)

ALLOWED_HOSTS = config('ALLOWED_HOSTS', default='localhost,127.0.0.1').split(',')


INSTALLED_APPS = [
    ...
    'books_app',
    ...
]
...


DATABASES = {
    'default': {
        'ENGINE': config('DB_ENGINE', default='django.db.backends.sqlite3'),
        'NAME': config('DB_NAME', default=str(BASE_DIR / 'db.sqlite3')),
        'USER': config('DB_USER', default=''),
        'PASSWORD': config('DB_PASSWORD', default=''),
        'HOST': config('DB_HOST', default=''),
        'PORT': config('DB_PORT', default=''),
    }
}
```

### ขั้นตอนที่ 9: รันแอปพลิเคชัน
```bash
docker compose up -d --build
```

### ขั้นตอนที่ 10: ทดสอบแอปพลิเคชัน
- เปิดเว็บเบราว์เซอร์และไปที่ `http://localhost:8110


### ขั้นตอนที่ 11: run migrations และสร้าง superuser
```bash
docker exec -it djangoweb sh -c "python manage.py migrate"
docker exec -it djangoweb sh -c "python manage.py createsuperuser"
```

- เปิดเว็บเบราว์เซอร์และไปที่ `http://localhost:8110` เพื่อตรวจสอบว่าโปรเจ็กต์ Django รันได้ถูกต้อง
- ไปที่ `http://localhost:8110/admin` เพื่อล็อกอินเข้าสู่แผงผู้ดูแลระบบ Django

### ขั้นตอนที่ 12: สร้าง dockerfile สำหรับ production
สร้างไฟล์ `Dockerfile.prod` ในโฟลเดอร์หลักของโปรเจ็กต์:
```Dockerfile
# Multi-stage build for production
# Stage 1: Builder
FROM python:3.13-slim-bookworm AS builder

# Install system dependencies
RUN apt-get update && apt-get install -y \
    curl \
    ca-certificates \
    libpq-dev \
    gcc \
    && rm -rf /var/lib/apt/lists/*

# Install uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Set environment variables for uv
ENV UV_COMPILE_BYTECODE=1
ENV UV_LINK_MODE=copy

# Create app user
RUN groupadd --system app && \
    useradd --system --gid app --create-home app

# Set working directory
WORKDIR /app

# Copy dependency files
COPY pyproject.toml uv.lock ./

# Install dependencies without the project itself
RUN uv sync --locked --no-install-project --no-editable

# Copy the project
COPY . .

# Install the project in non-editable mode
RUN uv sync --locked --no-editable

# Stage 2: Production
FROM python:3.13-slim-bookworm AS production

# Install runtime dependencies only
RUN apt-get update && apt-get install -y \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/* \
    && apt-get purge -y --auto-remove

# Create app user
RUN groupadd --system app && \
    useradd --system --gid app --create-home app

# Copy the virtual environment from builder stage
COPY --from=builder --chown=app:app /app/.venv /app/.venv

# Create application directories
RUN mkdir -p /app/staticfiles /app/media && \
    chown -R app:app /app

# Set working directory
WORKDIR /app

# Copy application code
COPY --chown=app:app . .

# Switch to non-root user
USER app

# Set the PATH to use the virtual environment
ENV PATH="/app/.venv/bin:$PATH"

# Expose port
EXPOSE 8000

# Health check
HEALTHCHECK --interval=30s --timeout=10s --start-period=5s --retries=3 \
    CMD curl -f http://localhost:8000/admin/ || exit 1

# Default command
CMD ["gunicorn", "bookstore_project.wsgi:application", "--bind", "0.0.0.0:8000", "--workers", "3", "--timeout", "120"]
```

### ขั้นตอนที่ 13: สร้างไฟล์ docker-compose.prod.yml
สร้างไฟล์ `docker-compose.prod.yml` ในโฟลเดอร์หลักของโปรเจ็กต์:
```yaml
networks:
  bookstore_network_prod:
    name: bookstore_network_prod
    driver: bridge

services:
  # PostgreSQL Database for Production
  pgdb:
    image: postgres:16-alpine
    container_name: pgdb_prod
    restart: always
    environment:
      POSTGRES_DB: ${DB_NAME:-bookstoredjuv}
      POSTGRES_USER: ${DB_USER:-postgres}
      POSTGRES_PASSWORD: ${DB_PASSWORD}
      POSTGRES_INITDB_ARGS: "--encoding=UTF-8"
    volumes:
      - postgres_data_prod:/var/lib/postgresql/data
      - /etc/timezone:/etc/timezone:ro
      - /etc/localtime:/etc/localtime:ro
    networks:
      - bookstore_network_prod
    healthcheck:
      test: ["CMD-SHELL", "pg_isready -U ${DB_USER:-postgres} -d ${DB_NAME:-bookstoredb}"]
      interval: 30s
      timeout: 10s
      retries: 5

  # Django Web Application for Production
  djangoweb:
    build:
      context: .
      dockerfile: Dockerfile.prod
    container_name: djangoweb_prod
    restart: always
    expose:
      - "8000"
    environment:
      # Django Settings for Production
      SECRET_KEY: "${SECRET_KEY}"
      DEBUG: "False"
      ALLOWED_HOSTS: ${ALLOWED_HOSTS:-localhost}
      
      # Database Configuration
      DB_ENGINE: django.db.backends.postgresql
      DB_NAME: ${DB_NAME:-bookstoredb}
      DB_USER: ${DB_USER:-postgres}
      DB_PASSWORD: ${DB_PASSWORD}
      DB_HOST: pgdb
      DB_PORT: 5432
      
      # Static and Media files
      STATIC_URL: /static/
      MEDIA_URL: /media/
      STATIC_ROOT: /app/staticfiles
      MEDIA_ROOT: /app/media
    volumes:
      - static_volume:/app/staticfiles
      - media_volume:/app/media
      - /etc/timezone:/etc/timezone:ro
      - /etc/localtime:/etc/localtime:ro
    depends_on:
      pgdb:
        condition: service_healthy
    networks:
      - bookstore_network_prod
    command: >
      sh -c "
        echo 'Production startup...' &&
        python manage.py migrate &&
        python manage.py collectstatic --noinput &&
        gunicorn bookstore_project.wsgi:application --bind 0.0.0.0:8000 --workers 3 --timeout 120
      "
    healthcheck:
      test: ["CMD", "curl", "-f", "http://localhost:8000/admin/"]
      interval: 30s
      timeout: 10s
      retries: 3

  # Nginx Reverse Proxy
  nginx:
    image: nginx:alpine
    container_name: nginx_prod
    restart: always
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./docker/nginx/nginx.conf:/etc/nginx/nginx.conf:ro
      - ./docker/nginx/default.conf:/etc/nginx/conf.d/default.conf:ro
      - static_volume:/app/staticfiles:ro
      - media_volume:/app/media:ro
      # SSL certificates (if using HTTPS)
      # - ./docker/nginx/ssl:/etc/nginx/ssl:ro
    depends_on:
      djangoweb:
        condition: service_healthy
    networks:
      - bookstore_network_prod

volumes:
  postgres_data_prod:
    driver: local
  static_volume:
    driver: local
  media_volume:
    driver: local
```

### ขั้นตอนที่ 14: เพิ่มไฟล์ nginx configuration nginx.conf และ default.conf
สร้างโฟลเดอร์ `docker/nginx/` และเพิ่มไฟล์ดังนี้:
สร้างไฟล์ `docker/nginx/nginx.conf`:
```nginx
worker_processes auto;
pid /var/run/nginx.pid;

events {
    worker_connections 1024;
    use epoll;
    multi_accept on;
}

http {
    include /etc/nginx/mime.types;
    default_type application/octet-stream;

    # Logging
    log_format main '$remote_addr - $remote_user [$time_local] "$request" '
                    '$status $body_bytes_sent "$http_referer" '
                    '"$http_user_agent" "$http_x_forwarded_for"';

    access_log /var/log/nginx/access.log main;
    error_log /var/log/nginx/error.log warn;

    # Performance
    sendfile on;
    tcp_nopush on;
    tcp_nodelay on;
    keepalive_timeout 65;
    types_hash_max_size 2048;
    server_tokens off;

    # Gzip compression
    gzip on;
    gzip_vary on;
    gzip_proxied any;
    gzip_comp_level 6;
    gzip_types
        text/plain
        text/css
        text/xml
        text/javascript
        application/json
        application/javascript
        application/xml+rss
        application/atom+xml
        image/svg+xml;

    # Include server configurations
    include /etc/nginx/conf.d/*.conf;
}
```
สร้างไฟล์ `docker/nginx/default.conf`:
```nginx
upstream django {
    server djangoweb:8000;
}

server {
    listen 80;
    server_name localhost;
    
    # Security headers
    add_header X-Frame-Options "SAMEORIGIN";
    add_header X-Content-Type-Options "nosniff";
    add_header X-XSS-Protection "1; mode=block";
    add_header Referrer-Policy "strict-origin-when-cross-origin";

    # Client max body size
    client_max_body_size 100M;

    # Static files
    location /static/ {
        alias /app/staticfiles/;
        expires 30d;
        add_header Cache-Control "public, immutable";
    }

    # Media files
    location /media/ {
        alias /app/media/;
        expires 7d;
        add_header Cache-Control "public";
    }

    # Django application
    location / {
        proxy_pass http://django;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
        proxy_redirect off;
        
        # Timeouts
        proxy_connect_timeout 30s;
        proxy_send_timeout 30s;
        proxy_read_timeout 30s;
    }

    # Health check endpoint
    location /health/ {
        access_log off;
        proxy_pass http://django;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

### ขั้นตอนที่ 15: แก้ไขการตั้งค่า Django สำหรับ Static Files
เปิดไฟล์ `bookstore_project/settings.py` และเพิ่มการตั้งค่า Static Files ดังนี้:
```python
STATIC_URL = 'static/'
STATIC_ROOT = config('STATIC_ROOT', default=str(BASE_DIR / 'staticfiles'))
```

### ขั้นตอนที่ 16: รันแอปพลิเคชันในโหมด Production
```bash
docker compose -f docker-compose.prod.yml up -d --build
```

### ขั้นตอนที่ 17: ทดสอบแอปพลิเคชัน Production
- เปิดเว็บเบราว์เซอร์และไปที่ `http://localhost` เพื่อตรวจสอบว่าโปรเจ็กต์ Django รันได้ถูกต้องในโหมด Production
- ไปที่ `http://localhost/admin` เพื่อล็อกอินเข้าสู่แผงผู้ดูแลระบบ Django

### ขั้นตอนที่ 18: migrate และสร้าง superuser ในโหมด Production
```bash
docker exec -it djangoweb_prod sh -c "python manage.py migrate"
docker exec -it djangoweb_prod sh -c "python manage.py createsuperuser"
```

### ขั้นตอนที่ 19: หยุดและลบคอนเทนเนอร์
```bash
docker compose down --rmi all
```