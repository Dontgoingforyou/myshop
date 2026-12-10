FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1
ENV PYTHONUNBUFFERED=1

WORKDIR /app

RUN sed -i \
        -e 's|http://deb.debian.org/debian|http://mirror.yandex.ru/debian|g' \
        -e 's|http://deb.debian.org/debian-security|http://mirror.yandex.ru/debian-security|g' \
        /etc/apt/sources.list.d/debian.sources \
    && apt-get update \
    && apt-get install -y --no-install-recommends \
        libpango-1.0-0 \
        libpangoft2-1.0-0 \
        libharfbuzz-subset0 \
        fonts-dejavu-core \
    && rm -rf /var/lib/apt/lists/*

COPY requirements.txt .
RUN pip install --no-cache-dir --timeout 120 --retries 8 -r requirements.txt

COPY myshop /app

CMD ["python", "manage.py", "runserver", "0.0.0.0:8000"]
