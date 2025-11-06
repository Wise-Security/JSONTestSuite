# Adding a New JSON Parser

This document describes how to add a new JSON parser under the `parsers/` directory using a standardized structure.

## Folder Structure
- `parsers/`
  - `test_<identifier>/`  
    - `Dockerfile`       # Builds the parser image
    - `Makefile`         # Defines build target and parser name
    - `<source files>`    # Parser source code, scripts, or binaries

Each new parser must reside in its own folder prefixed with `test_` followed by a unique identifier.

## Required Components

- **Dockerfile**: Builds a minimal Docker image that:
  - Uses the smallest feasible base image.
  - Installs, compiles, or assembles the parser.
  - Sets the working directory to `/workspace`.
  - Sets the parser executable as the `ENTRYPOINT`.
- **Makefile**: Defines a `ParserName` variable and a `build` target to build the Docker image.
- **Parser Files**: All files required to build or run the parser (source code, scripts, binaries).

The parser inside the container must read input JSON files from the mounted `/workspace` volume.

## Dockerfile Template
```dockerfile
FROM <minimal-base-image>

# Copy parser files into the container
COPY . /usr/local

# Install dependencies and build the parser
# (replace with language-specific commands)
RUN <install-dependencies> && \
    <build-or-install-parser>

# Set workdir to the workspace
WORKDIR /workspace
# Set parser as entrypoint (replace with actual executable)
ENTRYPOINT ["<parser-executable>"]
```

## Makefile Template
```makefile
# Parser folder identifier (must match folder name)
ParserName := test_<identifier>

.PHONY: build clean
build:
	# Build Docker image (use sudo if required)
	@echo "Building image wisesecurity/$(ParserName)..."
	@sudo docker build -t wisesecurity/$(ParserName) .

clean:
	# Remove the Docker image
	@echo "Removing image wisesecurity/$(ParserName)..."
	@sudo docker rmi wisesecurity/$(ParserName) || true
```

## Steps to Add a New Parser
1. Create a folder under `parsers/` named `test_<identifier>`.
2. Place all parser source files in this folder.
3. Add the `Dockerfile` based on the template above.
4. Add the `Makefile` and set `ParserName` accordingly.
5. Run `make build` inside the parser folder to build the Docker image.
6. Verify the image with:
   ```bash
   docker run --rm -v $(pwd)/..:/workspace wisesecurity/$(ParserName) <options>
   ```

That's it! Your new JSON parser is now containerized and ready for use.
