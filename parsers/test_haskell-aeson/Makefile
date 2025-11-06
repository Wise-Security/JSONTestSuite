## Makefile for building the Haskell Aeson parser Docker image
ParserName := test_haskell-aeson

## Define phony targets
.PHONY: build clean
build:
	@echo "Building image wisesecurity/$(ParserName)..."
	@sudo docker build -t wisesecurity/$(ParserName) .

clean:
	@echo "Removing image wisesecurity/$(ParserName)..."
	@sudo docker rmi wisesecurity/$(ParserName) || true
