FROM python:3.14-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    ANONYMIZED_TELEMETRY=False

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY servicio/ servicio/
COPY src/ src/

RUN useradd --create-home --uid 10001 app \
    && mkdir /app/vectorstore_sim /app/vectorstore \
    && chown app:app /app/vectorstore_sim /app/vectorstore
USER app

EXPOSE 8000

HEALTHCHECK --interval=5s --timeout=3s --retries=3 --start-period=20s \
    CMD python -c "import urllib.request as u; \
u.urlopen('http://127.0.0.1:8000/salud')"

CMD ["uvicorn", "servicio.main:app", "--host", "0.0.0.0", "--port", "8000"]
