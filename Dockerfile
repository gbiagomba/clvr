# Multi-stage Dockerfile for clvr with security best practices
# Supports multi-architecture builds (amd64, arm64)

# Stage 1: Builder
FROM python:3.12-slim AS builder

# Set build arguments
ARG TARGETPLATFORM
ARG BUILDPLATFORM

# Set working directory
WORKDIR /build

# Install build dependencies
RUN apt-get update && \
    apt-get install -y --no-install-recommends \
        gcc \
        python3-dev && \
    rm -rf /var/lib/apt/lists/*

# Copy requirements first for better caching
COPY requirements.txt .

# Create virtual environment and install dependencies
RUN python -m venv /opt/venv && \
    /opt/venv/bin/pip install --no-cache-dir --upgrade pip && \
    /opt/venv/bin/pip install --no-cache-dir -r requirements.txt

# Stage 2: Runtime
FROM python:3.12-slim

# Set labels for metadata
LABEL maintainer="Gilles Biagomba"
LABEL description="clvr - Command Line Vulnerability Reporter"
LABEL version="1.0.0"
LABEL org.opencontainers.image.source="https://github.com/yourusername/clvr"

# Set environment variables
ENV PYTHONUNBUFFERED=1 \
    PYTHONDONTWRITEBYTECODE=1 \
    PATH="/opt/venv/bin:$PATH" \
    CLVR_HOME="/home/clvr"

# Create non-root user with specific UID/GID
RUN groupadd -r -g 1000 clvr && \
    useradd -r -u 1000 -g clvr -m -d /home/clvr -s /bin/bash clvr

# Copy virtual environment from builder
COPY --from=builder --chown=clvr:clvr /opt/venv /opt/venv

# Set working directory
WORKDIR /home/clvr

# Copy application files with proper ownership
COPY --chown=clvr:clvr . .

# Create necessary directories
RUN mkdir -p examples schemas seeds docs && \
    chown -R clvr:clvr /home/clvr

# Make CLI executable
RUN chmod +x cli/clvr.py

# Switch to non-root user
USER clvr

# Health check
HEALTHCHECK --interval=30s --timeout=3s --start-period=5s --retries=3 \
    CMD python3 cli/clvr.py --help > /dev/null || exit 1

# Set the default entrypoint
ENTRYPOINT ["python3", "cli/clvr.py"]

# Default command
CMD ["--help"]
