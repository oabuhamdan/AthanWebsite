FROM python:3.12-slim-bookworm

# Add non-root user
RUN useradd wagtail

EXPOSE 8000

# Set non-secret environment variables
ENV PYTHONUNBUFFERED=1 \
    PORT=8000

# Install system packages
RUN apt-get update --yes --quiet && apt-get install --yes --quiet --no-install-recommends \
    build-essential \
    libpq-dev \
    libmariadb-dev \
    libjpeg62-turbo-dev \
    zlib1g-dev \
    libwebp-dev \
 && rm -rf /var/lib/apt/lists/*

# Install Gunicorn and Python requirements
RUN pip install "gunicorn==20.0.4"

COPY requirements.txt /
RUN pip install -r /requirements.txt

WORKDIR /app

# Set permissions for the app directory
RUN chown wagtail:wagtail /app

# Copy source code
COPY --chown=wagtail:wagtail . .

USER wagtail

# Remove collectstatic, migrations, and custom init from build!
# These must run at runtime, not build-time, to ensure they reflect the real database and env

# ENTRYPOINT or CMD uses a start script (which you’ll write)
CMD ["./start.sh"]
