 # Multi-stage build for test_rapidjson JSON parser (RapidJSON)
 FROM alpine:3.17 AS builder
 WORKDIR /build
 # Copy source files and Docker build Makefile
 COPY . .
 COPY Makefile.docker /build/Makefile.docker
 RUN apk add --no-cache g++ make && \
     make -f /build/Makefile.docker all

 FROM scratch
 # Use /workspace for JSON file volume
 WORKDIR /workspace
 # Copy compiled parser binary
 COPY --from=builder /build/parser /app/test_rapidjson_20170724
 # Set entrypoint to the parser executable
 ENTRYPOINT ["/app/test_rapidjson_20170724"]
