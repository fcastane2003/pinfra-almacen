# Multi-stage build para optimizar tamaño de imagen
FROM python:3.14-slim as builder

WORKDIR /build

# Instalar dependencias de compilación
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    libpq-dev \
    && rm -rf /var/lib/apt/lists/*

# Copiar requirements y crear rueda de dependencias
COPY requirements.txt .
RUN pip wheel --no-cache-dir --no-deps --wheel-dir /build/wheels -r requirements.txt

# Segunda etapa - runtime
FROM python:3.14-slim

WORKDIR /app

# Instalar dependencias de runtime solamente
RUN apt-get update && apt-get install -y --no-install-recommends \
    libpq5 \
    curl \
    && rm -rf /var/lib/apt/lists/*

# Crear usuario no-root
RUN useradd -m -u 1000 appuser

# Copiar ruedas desde builder
COPY --from=builder /build/wheels /wheels

# Instalar dependencias Python
COPY requirements.txt .
RUN pip install --no-cache /wheels/*

# Copiar código de la aplicación
COPY --chown=appuser:appuser src/ ./src/
COPY --chown=appuser:appuser app.py .
COPY --chown=appuser:appuser config.py .

# Crear directorios necesarios
RUN mkdir -p /app/logs /app/data && chown -R appuser:appuser /app

# Cambiar a usuario no-root
USER appuser

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=40s --retries=3 \
    CMD curl -f http://localhost:5000/health || exit 1

# Exponer puerto
EXPOSE 5000

# Configurar variables de entorno
ENV FLASK_APP=app.py \
    PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    FLASK_ENV=production

# Ejecutar con Gunicorn
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "4", "--worker-class", "sync", \
     "--timeout", "120", "--access-logfile", "-", "--error-logfile", "-", \
     "--log-level", "info", "app:app"]
