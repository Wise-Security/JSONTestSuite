 # Multi-stage build for test_qt JSON parser (Qt)
 FROM ubuntu:22.04 AS builder
 WORKDIR /build
 # Copy source files and Docker build Makefile
 COPY . .
 COPY Makefile.docker /build/Makefile.docker
 RUN apt-get update && apt-get install -y qtbase5-dev qt5-qmake build-essential && \
     make -f /build/Makefile.docker all

 FROM scratch
 # Use /workspace for JSON file volume
 WORKDIR /workspace
 # Copy compiled parser binary
 COPY --from=builder /build/parser /app/test_qt
 # Set entrypoint to the parser executable
 ENTRYPOINT ["/app/test_qt"]
