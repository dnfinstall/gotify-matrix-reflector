# Stage 1: Build environment
FROM python:3.13 AS builder

RUN apt-get update -y && apt-get upgrade -y && apt-get install -y --no-install-recommends \
    libolm-dev \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY requirements.txt ./

RUN python3 -m venv venv && venv/bin/pip install --no-cache-dir -r requirements.txt


FROM python:3.13-slim

RUN apt-get update -y && apt-get upgrade -y && apt-get install -y --no-install-recommends \
    firefox-esr \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app

COPY --from=builder /app/venv /app/venv


ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PATH="/app/venv/bin:$PATH" 

COPY main.py settings.py oidc.py ./

CMD ["python", "./main.py"]