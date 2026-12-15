# Fyno HR app – company server image
FROM python:3.12-slim-bookworm

ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 \
    HOST=0.0.0.0 PORT=5050 NO_BROWSER=1 FYNO_HR_DATA=/data TZ=Asia/Kolkata

# LibreOffice turns the Word templates into PDFs; the fonts keep the layout identical
# (agreement uses Inter, offer letter uses Noto Sans).
RUN apt-get update && apt-get install -y --no-install-recommends \
        libreoffice-writer-nogui fonts-inter fonts-noto-core fonts-liberation2 fonts-crosextra-carlito \
        tzdata curl \
    && rm -rf /var/lib/apt/lists/*

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
RUN rm -rf instance .venv tests/__pycache__ \
    && useradd --create-home --uid 1000 fyno && mkdir -p /data && chown -R fyno /data \
    && chmod +x deploy/entrypoint.sh

VOLUME ["/data"]
EXPOSE 5050
HEALTHCHECK --interval=60s --timeout=5s CMD curl -fsS http://127.0.0.1:5050/healthz || exit 1
ENTRYPOINT ["/app/deploy/entrypoint.sh"]
CMD ["python", "app.py"]
