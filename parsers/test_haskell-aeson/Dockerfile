# Multi-stage build for Haskell Aeson JSON parser
## Builder stage: compile with Stack
FROM haskell:8.10 AS builder
WORKDIR /build
# Copy parser sources
COPY . .
# Install GHC and dependencies, then build and copy binary
RUN stack setup && \
    stack build --copy-bins --local-bin-path /output

## Final stage: minimal image
FROM debian:bullseye-slim
# Create application directory for binary
WORKDIR /workspace
COPY --from=builder /output/testaeson /app/testaeson
# Parser executable reads JSON files from mounted /workspace
ENTRYPOINT ["/app/testaeson"]
