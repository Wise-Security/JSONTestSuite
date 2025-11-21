# Adding a New JSON Parser

This document describes how to add a new JSON parser under the `parsers/` directory using a standardized structure.

## Folder Structure
  - `parsers/`
    - `test_<identifier>/`  
      - `Dockerfile`       # Builds the parser image
      - `Makefile`         # Defines build target and parser name
      - [Optional] `Makefile.docker`  # Internal build rules for compiled parsers
      - [Optional] `build.sh`         # Helper script for complex builds (e.g., Qt)
    - `<source files>`    # Parser source code, scripts, or binaries

Each new parser must reside in its own folder prefixed with `test_` followed by a unique identifier.

## Required Components

- **Dockerfile**: Builds a minimal Docker image that:
  - Uses the smallest feasible base image.
  - Installs, compiles, or assembles the parser.
  - Sets the working directory to `/workspace`.
  - Sets the parser executable as the `ENTRYPOINT`.
 - **Makefile**: Defines a `ParserName` variable and a `build` target to build the Docker image.
   Optionally, include a separate **Makefile.docker** to specify compilation rules for compiled parsers; referenced by a multi-stage Dockerfile.
- **Parser Files**: All files required to build or run the parser (source code, scripts, binaries).

The parser inside the container must read input JSON files from the mounted `/workspace` volume.

## Dockerfile Template
### Single-Stage Dockerfile (Interpreted Parsers)
```dockerfile
FROM <minimal-base-image>

# Copy parser files into the container
COPY . /app

# Install dependencies and prepare the parser
RUN <install-dependencies> && \
    <setup-or-install-parser>

# Use /workspace for input JSON
WORKDIR /workspace
ENTRYPOINT ["<parser-executable>"]
```

### Multi-Stage Dockerfile (Compiled Parsers)
```dockerfile
# Stage 1: build parser binary
FROM <minimal-base-image> AS builder
WORKDIR /build
COPY . .
COPY Makefile.docker /build/Makefile.docker
RUN <install-build-deps> && make -f /build/Makefile.docker all

# Stage 2: runtime image
FROM scratch
WORKDIR /workspace
# Copy compiled binary into /app
COPY --from=builder /build/<binary> /app/<parser-folder>
ENTRYPOINT ["/app/<parser-folder>"]
```

## Makefile Template
```makefile
# Parser folder identifier (must match folder name exactly, case-sensitive)
ParserName := test_<identifier>

.PHONY: build clean
build:
	@echo "Building image wisesecurity/$(ParserName)..."
	@sudo docker build -t wisesecurity/$(ParserName) .

clean:
	@echo "Removing image wisesecurity/$(ParserName)..."
	@sudo docker rmi wisesecurity/$(ParserName) || true
```

## Steps to Add a New Parser
1. Create a folder under `parsers/` named `test_<identifier>`.
2. Place all parser source files in this folder.
3. Add the `Dockerfile` based on the template above.
4. Add the `Makefile` and set `ParserName` accordingly.
5. Run `make build` inside the parser folder to build the Docker image.
