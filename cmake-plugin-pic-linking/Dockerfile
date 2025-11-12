FROM ghcr.io/laude-institute/t-bench/ubuntu-24-04:20250624

ENV DEBIAN_FRONTEND=noninteractive \
    PYTHONUNBUFFERED=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1

WORKDIR /app

# Build dependencies (install available versions from the base image's repos)
RUN apt-get update && apt-get install -y --no-install-recommends \
    build-essential \
    cmake \
    gcc \
    g++ \
    gdb \
    file \
    make \
        binutils \
        python3-venv \
    python3 \
    python3-pip \
    && rm -rf /var/lib/apt/lists/*

# Verify installation
RUN cmake --version && gcc --version && g++ --version

# Create build directory
RUN mkdir -p /app/build /app/src

# Copy project sources (CMakeLists.txt, source code, but NOT tests or solution)
COPY src /app/src/
COPY CMakeLists.txt /app/
COPY smoke_test.cpp /app/

# Pre-create build directory structure
RUN mkdir -p /app/build

# Verify key files exist
RUN ls -la /app/CMakeLists.txt && \
    ls -la /app/smoke_test.cpp && \
    ls -la /app/src/

