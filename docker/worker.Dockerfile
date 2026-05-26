# This Dockerfile is for the worker service that processes the queued records in the database.
FROM python:3.14-slim

# Better container defaults for Python apps
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PYTHONPATH=/app/src

 # Set the working directory in the container
WORKDIR /app

# Copy the requirements file into the container
COPY requirements.txt /tmp/requirements.txt

# Install Python packages
RUN pip install --no-cache-dir --upgrade pip \
    && pip install --no-cache-dir -r /tmp/requirements.txt

# Copy source code
COPY src /app/src

# Create app user and writable data directory
RUN useradd --create-home --shell /bin/bash appuser \
    && chown -R appuser:appuser /app

# Switch to the app user
USER appuser

# Command to run the worker process
CMD ["celery", "-A", "src.worker.tasks", "worker", "--loglevel=debug"]
