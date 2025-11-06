# Multi-stage build for Go JSON parser
## Builder stage: compile Go binary statically
FROM golang:1.20-alpine AS builder
WORKDIR /src
COPY . .
RUN CGO_ENABLED=0 GOOS=linux go build -o test_json test_json.go

## Final stage: minimal image
FROM scratch
# Keep working directory at /workspace for mounted volume
WORKDIR /workspace
# Copy the built binary to a separate folder (/app) outside /workspace
COPY --from=builder /src/test_json /app/test_json
# Parser executable reads JSON files from the mounted /workspace
ENTRYPOINT ["/app/test_json"]
