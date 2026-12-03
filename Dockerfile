# ---------- Student Management System - Docker image ----------
FROM python:3.12-slim

# Do not write .pyc files; flush logs straight to the console
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1

WORKDIR /app

# Install dependencies first so this layer is cached between builds
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy the application source code
COPY . .

# Run as a non-root user for security
RUN useradd --create-home appuser && chown -R appuser /app
USER appuser

EXPOSE 5000

# Docker checks this endpoint to report the container as healthy
HEALTHCHECK --interval=30s --timeout=5s --retries=3 \
  CMD python -c "import urllib.request; urllib.request.urlopen('http://localhost:5000/health')" || exit 1

# --preload creates the app (and database tables) once before workers start
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "--workers", "2", "--preload", \
     "--access-logfile", "-", "wsgi:app"]
