# Multi-stage build for Jansson JSON parser
## Builder stage: compile static binary
FROM alpine:3.17 AS builder
WORKDIR /build
# Copy source files and Docker build Makefile
COPY . .
COPY Makefile.docker /build/Makefile.docker
RUN apk add --no-cache build-base make && \
    make -f /build/Makefile.docker all

## Final stage: minimal runtime image
FROM scratch
# Use /workspace for JSON file volume
WORKDIR /workspace
# Place binary outside workspace
COPY --from=builder /build/parser /app/test_jansson
# Parser reads JSON from /workspace
ENTRYPOINT ["/app/test_jansson"]
