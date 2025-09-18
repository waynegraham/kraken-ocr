FROM python:3.11-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    KRAKEN_VERSION=6.0.0

RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential pkg-config \
    libjpeg62-turbo-dev zlib1g-dev libpng-dev \
    libtiff5-dev libopenjp2-7-dev \
    poppler-utils ghostscript \
    libglib2.0-0 libgl1 \
    && rm -rf /var/lib/apt/lists/*

RUN pip install --no-cache-dir "kraken[pdf]==${KRAKEN_VERSION}" \
    watchdog==6.0.0 \
    pillow==11.3.0 \
    pdf2image==1.17.0 \
    kraken

RUN useradd -m -u 1000 app
USER app
WORKDIR /workspace

RUN kraken get 10.5281/zenodo.7050296