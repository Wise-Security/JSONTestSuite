 # Multi-stage build for test_cJSON_20160806 JSON parser
 FROM alpine:3.17 AS builder
 WORKDIR /build
 # Copy source files and Docker build Makefile
 COPY . .
 COPY Makefile.docker /build/Makefile.docker
 RUN apk add --no-cache build-base make && \
     make -f /build/Makefile.docker all

 FROM scratch
 # Mount JSON files volume under /workspace
 WORKDIR /workspace
 # Copy compiled parser binary
 COPY --from=builder /build/parser /app/test_cJSON_20160806
 # Set entrypoint to the parser executable
 ENTRYPOINT ["/app/test_cJSON_20160806"]
