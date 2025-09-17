# docker/gpu/Dockerfile
FROM nvidia/cuda:12.1.1-cudnn-runtime-ubuntu22.04

ARG DEBIAN_FRONTEND=noninteractive
ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    KRAKEN_VERSION=6.0.0

# Python 3.11 + basics
RUN apt-get update && apt-get install -y --no-install-recommends \
    python3.11 python3.11-venv python3-pip \
    build-essential pkg-config \
    libjpeg-turbo8-dev zlib1g-dev libpng-dev \
    libtiff5-dev libopenjp2-7-dev \
    poppler-utils ghostscript \
    libglib2.0-0 libgl1 \
    && rm -rf /var/lib/apt/lists/*

# Ensure pip points to py3.11
RUN update-alternatives --install /usr/bin/python python /usr/bin/python3.11 1 && \
    python -m pip install --upgrade pip

# Install a CUDA-enabled PyTorch first, then Kraken with PDF extras
# (Torch wheel index auto-selects CUDA build when on CUDA base)
RUN python -m pip install "torch==2.4.*" --index-url https://download.pytorch.org/whl/cu121 && \
    python -m pip install "kraken[pdf]==${KRAKEN_VERSION} "

# Non-root user
RUN useradd -m -u 1000 app
USER app
WORKDIR /workspace

ENTRYPOINT ["kraken"]