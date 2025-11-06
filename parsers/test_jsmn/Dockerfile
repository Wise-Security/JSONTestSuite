# Multi-stage build for JSMN JSON parser
FROM alpine:3.17 AS builder
WORKDIR /build
# Copy source files and Docker Makefile
COPY . .
COPY Makefile.docker /build/Makefile.docker
RUN apk add --no-cache build-base make && \
    make -f /build/Makefile.docker all

FROM scratch
# Use /workspace for JSON file volume
WORKDIR /workspace
# Place binary outside /workspace
COPY --from=builder /build/parser /app/test_jsmn
ENTRYPOINT ["/app/test_jsmn"]
