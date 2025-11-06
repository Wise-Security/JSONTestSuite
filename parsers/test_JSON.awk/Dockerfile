# Dockerfile for AWK-based JSON parser (JSON.awk)
FROM alpine:3.17
# Set working directory for JSON file volume
WORKDIR /workspace

# Copy parser scripts to /app
COPY . /app

# Install AWK interpreter
RUN apk add --no-cache gawk

# Parser reads JSON files from mounted /workspace
ENTRYPOINT ["gawk", "-f", "/app/JSON.awk"]
