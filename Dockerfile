# Use the official Python image as a builder
FROM python:3.11-slim as builder

# Set working directory
WORKDIR /usr/src/clvr

# Copy source code
COPY . .

# Install dependencies
RUN pip install jsonschema

# Make CLI executable
RUN chmod +x cli/clvr.py

# Use a minimal runtime image
FROM python:3.11-slim

# Create non-root user
RUN useradd -m clvr

WORKDIR /home/clvr
USER clvr

# Copy built app from builder stage
COPY --from=builder /usr/src/clvr /home/clvr

# Set the default entrypoint
ENTRYPOINT ["python3", "cli/clvr.py"]

# Default command
CMD ["--help"]