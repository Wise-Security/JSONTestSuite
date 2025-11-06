FROM alpine:3.17 AS builder
ARG JSON_C_VERSION=json-c-0.13
WORKDIR /build
# Copy source files and Docker Makefile
COPY . .
COPY Makefile.docker /build/Makefile.docker
RUN apk add --no-cache build-base make git cmake && \
    git clone https://github.com/json-c/json-c.git -b ${JSON_C_VERSION} && \
    cd json-c && \
    cmake -DBUILD_STATIC_LIBS=ON . && \
    make && \
    cd /build && \
    make -f /build/Makefile.docker all

FROM scratch
# Mount JSON files volume under /workspace
WORKDIR /workspace
# Copy pre-built binary to /app
COPY --from=builder /build/parser /app/test_json-c
# Set entrypoint to the parser executable
ENTRYPOINT ["/app/test_json-c"]
